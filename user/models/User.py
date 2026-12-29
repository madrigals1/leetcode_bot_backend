from django.db import models

from leetcode.services import refresh_user
from meta.models import BaseModel
from user.validators import USERNAME_VALIDATOR


class User(BaseModel):
    username = models.CharField(
        max_length=30,
        blank=False,
        null=False,
        unique=True,
        validators=[USERNAME_VALIDATOR],
    )
    data = models.JSONField(default=dict)
    solved = models.IntegerField(default=0)
    solved_cml = models.FloatField(default=0)
    solved_last_day = models.IntegerField(default=0)
    solved_last_7_days = models.IntegerField(default=0)
    solved_last_14_days = models.IntegerField(default=0)
    solved_last_30_days = models.IntegerField(default=0)
    solved_last_90_days = models.IntegerField(default=0)
    solved_last_365_days = models.IntegerField(default=0)
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    active_days_last_30 = models.IntegerField(default=0)

    def __str__(self):
        return f"User - {self.username}"  # type: ignore[attr-defined]

    def save(self, *args, **kwargs):
        self.username = self.username.lower()

        if not self.pk:
            self = refresh_user(self, should_save=False)

        super().save(*args, **kwargs)
