from django.db import models
from django.http import Http404

from leetcode.graphql.exceptions import LeetcodeUserDoesNotExist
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
    telegram_username = models.CharField(
        max_length=32,
        blank=True,
        null=True,
        unique=True,
        db_index=True,
    )

    def __str__(self):
        return f"User - {self.username}"  # type: ignore[attr-defined]

    def save(self, *args, **kwargs):
        if not self.pk:
            try:
                self = refresh_user(self, should_save=False)
            except LeetcodeUserDoesNotExist:
                raise Http404(f"User '{self.username}' not found on LeetCode")

        super().save(*args, **kwargs)
