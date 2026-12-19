from django import forms
from django.db import transaction
from django.core.exceptions import ValidationError

from meet.models import (
    Meet,
    RoundsOfDiscipline,
)

from .models import (
    CompetitionRound,
    CompetitionGroup,
    DisplaySettings,
)

from .services.parser import parse_group_text


class MeetForm(forms.ModelForm):
    class Meta:
        model = Meet

        fields = [
            "name",
            "date",
            "locations",
            "description",
            "format_type",
        ]

        widgets = {
            "date": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={"type": "datetime-local"}
            )
        }


class DisciplineForm(forms.ModelForm):
    class Meta:
        model = RoundsOfDiscipline
        fields = ["discipline", "rounds"]

    def __init__(self, *args, meet, **kwargs):
        super().__init__(*args, **kwargs)
        self.meet = meet

    def clean_rounds(self):
        rounds = self.cleaned_data["rounds"]

        if not 1 <= rounds <= 20:
            raise ValidationError(
                "Укажите от 1 до 20 раундов."
            )

        return rounds

    def clean_discipline(self):
        discipline = self.cleaned_data["discipline"]

        if RoundsOfDiscipline.objects.filter(
            meet=self.meet,
            discipline=discipline
        ).exists():
            raise ValidationError(
                "Дисциплина уже добавлена."
            )

        return discipline


class RoundForm(forms.ModelForm):
    class Meta:
        model = CompetitionRound
        fields = ["number", "is_final"]

    def __init__(self, *args, discipline, **kwargs):
        super().__init__(*args, **kwargs)
        self.discipline = discipline

    def clean_number(self):
        number = self.cleaned_data["number"]

        if not 1 <= number <= self.discipline.rounds:
            raise ValidationError(
                "Номер выходит за пределы "
                "количества раундов."
            )

        if CompetitionRound.objects.filter(
            discipline=self.discipline,
            number=number
        ).exists():
            raise ValidationError(
                "Такой раунд уже существует."
            )

        return number


class GroupForm(forms.ModelForm):

    source_text = forms.CharField(
        label="Участники и скрамблёры",

        help_text=(
            "Вставьте список участников с местами "
            "и список скрамблёров."
        ),

        widget=forms.Textarea(
            attrs={
                "rows": 18,

                "placeholder": (
                    "Участники\n"
                    "Глеб Вожегов ВС2\n"
                    "Данил Катеринич ВС7\n"
                    "Евгений Давиденко ВС3\n"
                    "\n"
                    "Скрамблёры\n"
                    "Владимир Березниченко\n"
                    "Владислав Березниченко"
                )
            }
        )
    )

    class Meta:
        model = CompetitionGroup

        fields = [
            "name",
            "custom_title"
        ]

    def __init__(
        self,
        *args,
        competition_round,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        self.competition_round = competition_round
        self.instance.round = competition_round

        # Восстанавливаем исходный текст
        # при редактировании существующей группы
        if self.instance.pk:

            lines = ["Участники"]

            for person in self.instance.participants:

                lines.append(
                    f"{person['name']} {person['seat']}"
                )

            lines.extend([
                "",
                "Скрамблёры"
            ])

            for person in self.instance.scramblers:

                lines.append(
                    person["name"]
                )

            self.fields["source_text"].initial = (
                "\n".join(lines)
            )

    def clean_name(self):

        name = self.cleaned_data["name"].strip()

        groups = CompetitionGroup.objects.filter(
            round=self.competition_round,
            name=name
        ).exclude(
            pk=self.instance.pk
        )

        if groups.exists():
            raise ValidationError(
                "Группа с таким названием уже существует."
            )

        return name

    def clean_source_text(self):

        text = self.cleaned_data["source_text"]

        self.parsed = parse_group_text(text)

        return text

    def save(self, commit=True):

        group = super().save(commit=False)

        group.round = self.competition_round

        group.participants = self.parsed[
            "participants"
        ]

        group.scramblers = self.parsed[
            "scramblers"
        ]

        if commit:
            group.save()

        return group


class DisplaySettingsForm(forms.ModelForm):
    class Meta:
        model = DisplaySettings
        exclude = ["meet"]

        widgets = {
            "background_color": forms.TextInput(
                attrs={"type": "color"}
            ),

            "text_color": forms.TextInput(
                attrs={"type": "color"}
            ),
        }

    def clean(self):
        cleaned = super().clean()

        for field in ("background_image", "logo"):
            image = cleaned.get(field)

            if image and image.size > 10 * 1024 * 1024:
                self.add_error(
                    field,
                    "Максимальный размер — 10 МБ."
                )

        return cleaned