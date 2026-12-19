from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from meet.models import Meet

from .models import (
    DisplayState,
    DisplaySettings
)


def channel_name(meet_id):
    return f"scoreboard_{meet_id}"


def serialize_state(meet_id):

    meet = Meet.objects.get(pk=meet_id)

    state, _ = DisplayState.objects.get_or_create(
        meet=meet
    )

    settings, _ = DisplaySettings.objects.get_or_create(
        meet=meet
    )

    group = state.selected_group

    group_data = None

    if group:

        group_data = {
            "id": group.pk,
            "title": group.title,
            "participants": group.participants,
            "scramblers": group.scramblers
        }

    return {
        "type": "update",

        "meet_name": meet.name,

        "group": group_data,

        "settings": {

            "background_color":
                settings.background_color,

            "background_image": (
                settings.background_image.url
                if settings.background_image
                else None
            ),

            "logo": (
                settings.logo.url
                if settings.logo
                else None
            ),

            "text_color":
                settings.text_color,

            "title_font_size":
                settings.title_font_size,

            "participant_font_size":
                settings.participant_font_size,

            "scrambler_font_size":
                settings.scrambler_font_size,

            "font_family":
                settings.font_family,

            "font_weight":
                settings.font_weight,

            "row_spacing":
                settings.row_spacing,

            "text_align":
                settings.text_align,

            "auto_scale":
                settings.auto_scale
        }
    }


def broadcast_state(meet_id, sound=None):

    data = serialize_state(meet_id)

    if sound:
        data["sound"] = sound

    async_to_sync(
        get_channel_layer().group_send
    )(
        channel_name(meet_id),
        {
            "type": "display.message",
            "data": data
        }
    )