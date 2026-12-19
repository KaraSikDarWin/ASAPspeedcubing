from asgiref.sync import async_to_sync

from channels.generic.websocket import JsonWebsocketConsumer

from meet.models import Meet

from .models import CompetitionGroup, DisplayState

from .state import (
    channel_name,
    serialize_state,
    broadcast_state,
)


class DisplayConsumer(JsonWebsocketConsumer):

    def connect(self):
        self.meet_id = self.scope[
            "url_route"
        ]["kwargs"]["meet_id"]

        if not Meet.objects.filter(
            pk=self.meet_id
        ).exists():
            self.close(code=4404)
            return

        self.room_group_name = channel_name(
            self.meet_id
        )

        async_to_sync(
            self.channel_layer.group_add
        )(
            self.room_group_name,
            self.channel_name
        )

        self.accept()

        self.send_json(
            serialize_state(self.meet_id)
        )

    def disconnect(self, close_code):
        if hasattr(self, "room_group_name"):
            async_to_sync(
                self.channel_layer.group_discard
            )(
                self.room_group_name,
                self.channel_name
            )

    def receive_json(self, content, **kwargs):
        user = self.scope["user"]

        if not (
            user.is_authenticated
            and user.is_active
            and user.is_staff
        ):
            self.send_json({
                "type": "error",
                "message": "Недостаточно прав."
            })

            return

        command = content.get("type")

        if command == "selectPage":
            self.select_group(content)

        elif command == "showLogo":
            self.show_logo()

        elif command == "playSound":
            self.play_sound(content)

        else:
            self.send_json({
                "type": "error",
                "message": "Неизвестная команда."
            })

    def select_group(self, content):
        group_id = content.get("group_id")

        if type(group_id) is not int:
            return

        group = CompetitionGroup.objects.filter(
            pk=group_id,
            round__discipline__meet_id=self.meet_id
        ).first()

        if not group:
            self.send_json({
                "type": "error",
                "message": "Группа не найдена."
            })

            return

        DisplayState.objects.update_or_create(
            meet_id=self.meet_id,
            defaults={
                "selected_group": group
            }
        )

        broadcast_state(
            self.meet_id,
            sound="anons"
        )

    def show_logo(self):
        DisplayState.objects.update_or_create(
            meet_id=self.meet_id,
            defaults={
                "selected_group": None
            }
        )

        broadcast_state(self.meet_id)

    def play_sound(self, content):
        sound = content.get("sound")

        if sound != "last":
            return

        state, _ = DisplayState.objects.get_or_create(
            meet_id=self.meet_id
        )

        if not state.selected_group_id:
            return

        if content.get("group_id") != state.selected_group_id:
            return

        async_to_sync(
            self.channel_layer.group_send
        )(
            self.room_group_name,
            {
                "type": "display.message",
                "data": {
                    "type": "playSound",
                    "sound": "last"
                }
            }
        )

    def display_message(self, event):
        self.send_json(event["data"])