from django.urls import path

from .consumers import DisplayConsumer


websocket_urlpatterns = [
    path(
        "ws/scoreboard/<int:meet_id>/",
        DisplayConsumer.as_asgi()
    ),
]