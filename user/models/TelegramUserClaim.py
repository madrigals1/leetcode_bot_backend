from django.db import models

from meta.models import BaseModel


class TelegramUserClaim(BaseModel):
    telegram_username = models.CharField(
        max_length=32,
        blank=False,
        null=False,
        unique=True,
        db_index=True,
    )
    leetcode_username = models.CharField(
        max_length=30,
        blank=False,
        null=False,
        db_index=True,
    )
    chat_id = models.CharField(
        max_length=255,
        blank=False,
        null=False,
        db_index=True,
    )

    def __str__(self):
        return f"{self.telegram_username} -> {self.leetcode_username}"

    class Meta:
        ordering = BaseModel.Meta.ordering
