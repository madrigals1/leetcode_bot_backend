from django.db import models

from meta.models import BaseModel
from subscription import types


class Subscription(BaseModel):
    channel = models.ForeignKey(
        "channel.Channel",
        on_delete=models.CASCADE,
        related_name="subscriptions",
        null=False,
    )
    type = models.CharField(max_length=255, choices=types.SUBSCRIPTION__TYPES)

    def __str__(self):
        return f"Subscription - {self.id}"  # type: ignore[attr-defined]

    class Meta:
        ordering = BaseModel.Meta.ordering
        unique_together = ["channel", "type"]
