from django.core.validators import RegexValidator
from django.db import models
from django.http import Http404

from leetcode.graphql.exceptions import LeetcodeUserDoesNotExist
from leetcode.services import refresh_user
from meta.models import BaseModel


class User(BaseModel):
    username = models.CharField(
        max_length=30,
        blank=False,
        null=False,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[a-zA-Z0-9_-]+$",
                message="Username can only contain letters, numbers, hyphens and underscores",
            )
        ],
    )
    data = models.JSONField(default=dict)
    solved = models.IntegerField(default=0)
    solved_cml = models.FloatField(default=0)

    def __str__(self):
        return f"User - {self.id}"  # type: ignore[attr-defined]

    def save(self, *args, **kwargs):
        if not self.pk:
            try:
                self = refresh_user(self, should_save=False)
            except LeetcodeUserDoesNotExist:
                raise Http404(f"User '{self.username}' not found on LeetCode")

        super().save(*args, **kwargs)
