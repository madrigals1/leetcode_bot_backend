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
        return f"Channel - {self.id}"  # type: ignore[attr-defined]

    class Meta:
        ordering = BaseModel.Meta.ordering
        unique_together = ["chat_id", "provider"]
