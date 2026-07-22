from django.db import models

from meta.models import BaseModel


class ChannelUser(BaseModel):
    channel = models.ForeignKey(
        "channel.Channel",
        on_delete=models.CASCADE,
        related_name="channel_users",
        null=False,
    )
    user = models.ForeignKey(
        "user.User", on_delete=models.CASCADE, related_name="channel_users", null=False
    )

    def __str__(self):
        return f"ChannelUser - {self.id}"  # type: ignore[attr-defined]

    class Meta:
        ordering = BaseModel.Meta.ordering
        unique_together = ["channel", "user"]
