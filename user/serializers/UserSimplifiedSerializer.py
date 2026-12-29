from rest_framework import serializers

from user.models import User


class UserSimplifiedSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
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
        ]
        read_only_fields = fields
