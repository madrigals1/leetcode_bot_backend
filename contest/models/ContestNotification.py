from django.db import models

from meta.models import BaseModel


class ContestNotification(BaseModel):
    contest = models.ForeignKey(
        "contest.Contest", on_delete=models.CASCADE, related_name="notifications"
    )
    subscription = models.ForeignKey(
        "subscription.Subscription",
        on_delete=models.CASCADE,
        related_name="contest_notifications",
    )
    is_notified = models.BooleanField(default=False)

    def __str__(self):
        return f"ContestNotification - {self.id}"  # type: ignore[attr-defined]

    class Meta:
        ordering = BaseModel.Meta.ordering
        unique_together = ("contest", "subscription")
