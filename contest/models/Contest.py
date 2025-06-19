from django.db import models

from contest import types
from meta.models import BaseModel


class Contest(BaseModel):
    name = models.CharField(max_length=255, blank=False, null=False)
    contest_url = models.URLField(max_length=1023, blank=False, null=False)
    start_time = models.DateTimeField(blank=False, null=False)
    end_time = models.DateTimeField(blank=False, null=False)
    duration = models.FloatField(default=0)
    site = models.CharField(max_length=255, choices=types.CONTEST__SITES)
    in_24_hours = models.BooleanField(default=False)
    status = models.CharField(
        max_length=255,
        choices=types.CONTEST__STATUSES,
        default=types.CONTEST__STATUS__BEFORE,
    )

    def __str__(self):
        return f"Contest - {self.id}"  # type: ignore[attr-defined]

    class Meta:
        ordering = BaseModel.Meta.ordering
        unique_together = ("name", "start_time")
