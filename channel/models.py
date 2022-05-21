from django.db import models

from channel import types
from meta.models import BaseModel


class Channel(BaseModel):
    chat_id = models.CharField(max_length=255, blank=False, null=False)
    provider = models.CharField(
        max_length=255, choices=types.CHANNEL__PROVIDERS, null=False
    )
    user_limit = models.IntegerField(default=30)

    def __str__(self):
        return f"Channel - {self.id}"


class ChannelUser(BaseModel):
    channel = models.ForeignKey(
        "channel.Channel",
        on_delete=models.CASCADE,
        related_name="channel_users",
        null=False,
    )
    user = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        related_name="channel_users",
        null=False,
    )

    def __str__(self):
        return f"ChannelUser - {self.id}"

    class Meta:
        ordering = BaseModel.Meta.ordering
        unique_together = ["channel", "user"]
