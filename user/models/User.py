from django.db import models

from leetcode import LeetcodeService
from meta.models import BaseModel


class User(BaseModel):
    username = models.CharField(max_length=100, blank=False, null=False, unique=True)
    data = models.JSONField(default=dict)
    solved = models.IntegerField(default=0)

    def __str__(self):
        return f"User - {self.id}"

    def save(self, *args, **kwargs):
        if not self.pk:
            leetcode_data = LeetcodeService.get_data_from_username(self.username)
            self.data = leetcode_data.toJSON()
            self.solved = leetcode_data.solved

        super().save(*args, **kwargs)
