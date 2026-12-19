from django.db import models
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
    RegexValidator,
)

from meet.models import Meet, RoundsOfDiscipline


color_validator = RegexValidator(
    regex=r"^#[0-9a-fA-F]{6}$",
    message="Укажите цвет в формате #FFFFFF"
)


class CompetitionRound(models.Model):
    discipline = models.ForeignKey(
        RoundsOfDiscipline,
        on_delete=models.CASCADE,
        related_name="scoreboard_rounds",
        verbose_name="Дисциплина"
    )

    number = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name="Номер раунда"
    )

    is_final = models.BooleanField(
        default=False,
        verbose_name="Финал"
    )

    class Meta:
        ordering = ["number"]
        unique_together = ("discipline", "number")
        verbose_name = "Раунд"
        verbose_name_plural = "Раунды"

    def __str__(self):
        name = self.discipline.discipline.name

        if self.is_final:
            return f"{name} Финал"

        return f"{name} Раунд {self.number}"


class CompetitionGroup(models.Model):
    round = models.ForeignKey(
        CompetitionRound,
        on_delete=models.CASCADE,
        related_name="groups",
        verbose_name="Раунд"
    )

    name = models.CharField(
        max_length=30,
        verbose_name="Номер или название группы"
    )

    custom_title = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Свой заголовок"
    )

    participants = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Участники"
    )

    scramblers = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Скрамблёры"
    )

    class Meta:
        unique_together = ("round", "name")
        ordering = ["id"]
        verbose_name = "Группа"
        verbose_name_plural = "Группы"

    @property
    def title(self):
        if self.custom_title:
            return self.custom_title

        return f"{self.round} Группа {self.name}"

    def __str__(self):
        return self.title


class DisplayState(models.Model):
    meet = models.OneToOneField(
        Meet,
        on_delete=models.CASCADE,
        related_name="scoreboard_state",
        verbose_name="Соревнование"
    )

    selected_group = models.ForeignKey(
        CompetitionGroup,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Текущая группа"
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        verbose_name = "Состояние экрана"
        verbose_name_plural = "Состояния экранов"

    def __str__(self):
        return f"Экран — {self.meet}"


class DisplaySettings(models.Model):

    FONT_CHOICES = [
        ("Arial", "Arial"),
        ("Verdana", "Verdana"),
        ("Tahoma", "Tahoma"),
        ("Georgia", "Georgia"),
        ("Times New Roman", "Times New Roman"),
    ]

    ALIGN_CHOICES = [
        ("left", "Слева"),
        ("center", "По центру"),
        ("right", "Справа"),
    ]

    meet = models.OneToOneField(
        Meet,
        on_delete=models.CASCADE,
        related_name="scoreboard_settings",
        verbose_name="Соревнование"
    )

    background_color = models.CharField(
        max_length=7,
        default="#FFFFFF",
        validators=[color_validator],
        verbose_name="Цвет фона"
    )

    background_image = models.ImageField(
        upload_to="scoreboard/backgrounds/",
        blank=True,
        verbose_name="Фоновое изображение"
    )

    logo = models.ImageField(
        upload_to="scoreboard/logos/",
        blank=True,
        verbose_name="Изображение заставки"
    )

    text_color = models.CharField(
        max_length=7,
        default="#000000",
        validators=[color_validator],
        verbose_name="Цвет текста"
    )

    title_font_size = models.PositiveIntegerField(
        default=64,
        validators=[
            MinValueValidator(12),
            MaxValueValidator(250)
        ],
        verbose_name="Размер заголовка"
    )

    participant_font_size = models.PositiveIntegerField(
        default=48,
        validators=[
            MinValueValidator(12),
            MaxValueValidator(250)
        ],
        verbose_name="Размер текста участников"
    )

    scrambler_font_size = models.PositiveIntegerField(
        default=40,
        validators=[
            MinValueValidator(12),
            MaxValueValidator(250)
        ],
        verbose_name="Размер текста скрамблёров"
    )

    font_family = models.CharField(
        max_length=50,
        choices=FONT_CHOICES,
        default="Arial",
        verbose_name="Шрифт"
    )

    font_weight = models.PositiveIntegerField(
        choices=[
            (400, "Обычный"),
            (600, "Полужирный"),
            (700, "Жирный"),
        ],
        default=700,
        verbose_name="Жирность"
    )

    row_spacing = models.PositiveIntegerField(
        default=8,
        validators=[MaxValueValidator(100)],
        verbose_name="Расстояние между строками"
    )

    text_align = models.CharField(
        max_length=10,
        choices=ALIGN_CHOICES,
        default="center",
        verbose_name="Выравнивание"
    )

    auto_scale = models.BooleanField(
        default=True,
        verbose_name="Автомасштабирование"
    )

    class Meta:
        verbose_name = "Настройки экрана"
        verbose_name_plural = "Настройки экранов"

    def __str__(self):
        return f"Оформление — {self.meet}"