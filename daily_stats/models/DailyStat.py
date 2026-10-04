from django.db import models

from meta.models import BaseModel


class DailyStat(BaseModel):
    user = models.ForeignKey(
        "user.User",
        on_delete=models.CASCADE,
        related_name="daily_stats",
        null=False,
    )
    date = models.DateField(db_index=True)
    solved = models.IntegerField(default=0)
    solved_cml = models.FloatField(default=0)
    # Position of the user in each channel they belong to, keyed by chat_id
    # e.g. {"-100123": 3, "-100456": 1}
    placements = models.JSONField(default=dict)

    def __str__(self):
        return f"DailyStat - {self.user.username} - {self.date}"  # type: ignore[attr-defined]

    class Meta:
        db_table = "daily_stats"
        ordering = ["-date", "user__username"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "date"],
                name="unique_user_date",
            ),
        ]
