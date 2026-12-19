from django.contrib import admin

from .models import (
    CompetitionRound,
    CompetitionGroup,
    DisplayState,
    DisplaySettings
)


@admin.register(CompetitionGroup)
class CompetitionGroupAdmin(admin.ModelAdmin):

    list_display = [
        "name",
        "round",
        "participant_count",
        "scrambler_count"
    ]

    list_filter = [
        "round__discipline",
        "round"
    ]

    search_fields = [
        "name",
        "custom_title"
    ]

    @admin.display(description="Участников")
    def participant_count(self, obj):
        return len(obj.participants)

    @admin.display(description="Скрамблёров")
    def scrambler_count(self, obj):
        return len(obj.scramblers)


@admin.register(CompetitionRound)
class CompetitionRoundAdmin(admin.ModelAdmin):

    list_display = [
        "discipline",
        "number",
        "is_final"
    ]


admin.site.register(DisplayState)
admin.site.register(DisplaySettings)