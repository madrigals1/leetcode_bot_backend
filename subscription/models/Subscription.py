from datetime import datetime

from django.db import models

from contest.models import Contest, ContestNotification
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
        return f"Subscription - {self.id}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        # Create Notification for each contest
        if self.type == types.SUBSCRIPTION__TYPE__CONTEST:
            for contest in Contest.objects.filter(start_time__gte=datetime.now()).only(
                "id"
            ):
                ContestNotification.objects.create(
                    contest_id=contest.id, subscription_id=self.id
                )

    class Meta:
        ordering = BaseModel.Meta.ordering
        unique_together = ["channel", "type"]
