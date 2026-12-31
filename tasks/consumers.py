import json

from channels.generic.websocket import AsyncWebsocketConsumer


class TaskNotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]

        # Sirf logged-in users ko connection allow karo.
        if not user.is_authenticated:
            await self.close()
            return

        # Har user ka apna notification group hoga.
        self.group_name = f"task_notifications_{user.pk}"

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name,
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Connection reject hua ho toh group_name nahi bana hoga.
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(
                self.group_name,
                self.channel_name,
            )

    async def task_notification(self, event):
        # Group se aaya message browser ko bhejo.
        await self.send(text_data=json.dumps({
            "message": event["message"],
        }))