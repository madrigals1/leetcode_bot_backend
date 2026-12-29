from rest_framework import serializers

from user.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "url",
            "username",
            "solved",
            "solved_cml",
            "solved_last_day",
            "solved_last_7_days",
            "solved_last_14_days",
            "solved_last_30_days",
            "solved_last_90_days",
            "solved_last_365_days",
            "current_streak",
            "longest_streak",
            "active_days_last_30",
            "data",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "url",
            "solved",
            "solved_cml",
            "solved_last_day",
            "solved_last_7_days",
            "solved_last_14_days",
            "solved_last_30_days",
            "solved_last_90_days",
            "solved_last_365_days",
            "current_streak",
            "longest_streak",
            "active_days_last_30",
            "data",
            "created_at",
            "updated_at",
        ]
