from django.core.validators import MinValueValidator
from django.db import models

from meta.models import BaseModel


class Channel(BaseModel):
    chat_id = models.CharField(
        max_length=255,
        blank=False,
        null=False,
        unique=True,
        db_index=True,
    )
    user_limit = models.IntegerField(default=30, validators=[MinValueValidator(1)])

    def __str__(self):
        return f"Channel - {self.chat_id}"  # type: ignore[attr-defined]

    class Meta:
        ordering = BaseModel.Meta.ordering
