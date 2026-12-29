from rest_framework import serializers

from daily_stats.services import get_solved_last_90_days
from user.models import User


class UserSerializer(serializers.ModelSerializer):
    solved_last_90_days = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "url",
            "username",
            "solved",
            "solved_cml",
            "solved_last_90_days",
            "data",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "url",
            "solved",
            "solved_cml",
            "solved_last_90_days",
            "data",
            "created_at",
            "updated_at",
        ]

    def get_solved_last_90_days(self, obj) -> int:
        return get_solved_last_90_days(obj)
