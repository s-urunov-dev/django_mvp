import json

from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth import get_user_model
import jwt
from django.conf import settings


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        User = get_user_model()
        token = self.scope["query_string"].decode().split("token=")[-1]
        print(token)

        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
            user_id = payload.get("user_id")
            self.scope["user"] = await User.objects.aget(id=user_id)
        except Exception as e:
            self.scope["user"] = None
            await self.close()
            return

        user = self.scope["user"]

        if user:
            if getattr(user, "role", None) == "worker":
                await self.channel_layer.group_add("workers", self.channel_name)
            elif getattr(user, "role", None) == "client":
                await self.channel_layer.group_add(f"client_{user.id}", self.channel_name)
            elif getattr(user, "role", None) == "admin":
                await self.channel_layer.group_add("admin", self.channel_name)

            await self.accept()
        else:
            await self.close()

    async def disconnect(self, close_code):
        user = self.scope.get("user")
        if user:
            if getattr(user, "role", None) == "worker":
                await self.channel_layer.group_discard("workers", self.channel_name)
            elif getattr(user, "role", None) == "client":
                await self.channel_layer.group_discard(f"client_{user.id}", self.channel_name)
            elif getattr(user, "role", None) == "admin":
                await self.channel_layer.group_discard("admin", self.channel_name)

    async def send_notification(self, event):
        await self.send(text_data=json.dumps(event["content"]))
