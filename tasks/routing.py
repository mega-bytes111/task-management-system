from django.urls import path

from .consumers import TaskNotificationConsumer


websocket_urlpatterns = [
    path(
        "ws/tasks/notifications/",
        TaskNotificationConsumer.as_asgi(),
    ),
]