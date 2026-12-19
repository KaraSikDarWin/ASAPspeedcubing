from django.urls import path

from . import views


app_name = "scoreboard"


urlpatterns = [
    path(
        "",
        views.index,
        name="index"
    ),

    path(
        "create/",
        views.create_meet,
        name="create_meet"
    ),

    path(
        "<int:meet_id>/",
        views.competition,
        name="competition"
    ),

    path(
        "<int:meet_id>/discipline/create/",
        views.create_discipline,
        name="create_discipline"
    ),

    path(
        "discipline/<int:discipline_id>/round/create/",
        views.create_round,
        name="create_round"
    ),

    path(
        "round/<int:round_id>/group/create/",
        views.create_group,
        name="create_group"
    ),

    path(
        "group/<int:group_id>/edit/",
        views.edit_group,
        name="edit_group"
    ),

    path(
        "group/<int:group_id>/delete/",
        views.delete_group,
        name="delete_group"
    ),

    path(
        "<int:meet_id>/control/",
        views.control,
        name="control"
    ),

    path(
        "<int:meet_id>/display/",
        views.display,
        name="display"
    ),

    path(
        "<int:meet_id>/settings/",
        views.display_settings,
        name="settings"
    ),
]