from django.db import models

from meta.models import BaseModel


class User(BaseModel):
    username = models.CharField(max_length=100, blank=False, null=False, unique=True)
    data = models.JSONField(default=dict)

    def __str__(self):
        return f"User - {self.id}"
