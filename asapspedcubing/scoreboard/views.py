from django.contrib.admin.views.decorators import (
    staff_member_required
)

from django.db import transaction

from django.shortcuts import (
    render,
    redirect,
    get_object_or_404,
)

from django.views.decorators.http import require_POST

from meet.models import Meet, RoundsOfDiscipline

from .models import (
    CompetitionRound,
    CompetitionGroup,
    DisplaySettings,
)

from .forms import (
    MeetForm,
    DisciplineForm,
    RoundForm,
    GroupForm,
    DisplaySettingsForm,
)

from .state import broadcast_state


def organizer_required(view):
    return staff_member_required(
        view,
        login_url="/auth/login/"
    )


@organizer_required
def index(request):
    return render(
        request,
        "scoreboard/index.html",
        {
            "meets": Meet.objects.all()
        }
    )


@organizer_required
def create_meet(request):
    form = MeetForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        meet = form.save()

        return redirect(
            "scoreboard:competition",
            meet_id=meet.pk
        )

    return render(
        request,
        "scoreboard/form.html",
        {
            "form": form,
            "title": "Создание соревнования"
        }
    )


@organizer_required
def competition(request, meet_id):
    meet = get_object_or_404(Meet, pk=meet_id)

    disciplines = RoundsOfDiscipline.objects.filter(
        meet=meet
    ).select_related(
        "discipline"
    ).prefetch_related(
        "scoreboard_rounds__groups"
    )

    return render(
        request,
        "scoreboard/competition.html",
        {
            "meet": meet,
            "disciplines": disciplines
        }
    )


@organizer_required
def create_discipline(request, meet_id):
    meet = get_object_or_404(Meet, pk=meet_id)

    form = DisciplineForm(
        request.POST or None,
        meet=meet
    )

    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            discipline = form.save(commit=False)
            discipline.meet = meet
            discipline.save()

            for number in range(
                1, discipline.rounds + 1
            ):
                CompetitionRound.objects.create(
                    discipline=discipline,
                    number=number,
                    is_final=(
                        number == discipline.rounds
                    )
                )

        return redirect(
            "scoreboard:competition",
            meet_id=meet.pk
        )

    return render(
        request,
        "scoreboard/form.html",
        {
            "form": form,
            "title": "Добавление дисциплины",
            "meet": meet
        }
    )


@organizer_required
def create_round(request, discipline_id):
    discipline = get_object_or_404(
        RoundsOfDiscipline,
        pk=discipline_id
    )

    form = RoundForm(
        request.POST or None,
        discipline=discipline
    )

    if request.method == "POST" and form.is_valid():
        competition_round = form.save(commit=False)

        competition_round.discipline = discipline
        competition_round.save()

        return redirect(
            "scoreboard:competition",
            meet_id=discipline.meet_id
        )

    return render(
        request,
        "scoreboard/form.html",
        {
            "form": form,
            "title": "Создание раунда",
            "meet": discipline.meet
        }
    )


@organizer_required
def create_group(request, round_id):
    competition_round = get_object_or_404(
        CompetitionRound,
        pk=round_id
    )

    meet = competition_round.discipline.meet

    form = GroupForm(
        request.POST or None,
        competition_round=competition_round
    )

    if request.method == "POST" and form.is_valid():
        form.save()

        return redirect(
            "scoreboard:competition",
            meet_id=meet.pk
        )

    return render(
        request,
        "scoreboard/form.html",
        {
            "form": form,
            "title": f"Создание группы — {competition_round}",
            "meet": meet
        }
    )


@organizer_required
def edit_group(request, group_id):
    group = get_object_or_404(
        CompetitionGroup,
        pk=group_id
    )

    meet = group.round.discipline.meet

    form = GroupForm(
        request.POST or None,
        instance=group,
        competition_round=group.round
    )

    if request.method == "POST" and form.is_valid():
        form.save()

        broadcast_state(meet.pk)

        return redirect(
            "scoreboard:competition",
            meet_id=meet.pk
        )

    return render(
        request,
        "scoreboard/form.html",
        {
            "form": form,
            "title": f"Редактирование — {group}",
            "meet": meet
        }
    )


@organizer_required
@require_POST
def delete_group(request, group_id):
    group = get_object_or_404(
        CompetitionGroup,
        pk=group_id
    )

    meet_id = group.round.discipline.meet_id

    group.delete()

    broadcast_state(meet_id)

    return redirect(
        "scoreboard:competition",
        meet_id=meet_id
    )


@organizer_required
def control(request, meet_id):
    meet = get_object_or_404(
        Meet,
        pk=meet_id
    )

    disciplines = RoundsOfDiscipline.objects.filter(
        meet=meet
    ).select_related(
        "discipline"
    ).prefetch_related(
        "scoreboard_rounds__groups"
    )

    return render(
        request,
        "scoreboard/control.html",
        {
            "meet": meet,
            "disciplines": disciplines
        }
    )


def display(request, meet_id):
    meet = get_object_or_404(
        Meet,
        pk=meet_id
    )

    return render(
        request,
        "scoreboard/display.html",
        {
            "meet": meet
        }
    )


@organizer_required
def display_settings(request, meet_id):
    meet = get_object_or_404(
        Meet,
        pk=meet_id
    )

    settings, _ = DisplaySettings.objects.get_or_create(
        meet=meet
    )

    form = DisplaySettingsForm(
        request.POST or None,
        request.FILES or None,
        instance=settings
    )

    if request.method == "POST" and form.is_valid():
        form.save()

        broadcast_state(meet.pk)

        return redirect(
            "scoreboard:control",
            meet_id=meet.pk
        )

    return render(
        request,
        "scoreboard/form.html",
        {
            "form": form,
            "title": "Настройки экрана",
            "meet": meet
        }
    )