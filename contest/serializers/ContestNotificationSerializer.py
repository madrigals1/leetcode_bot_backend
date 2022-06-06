from rest_framework import serializers

from contest.models import ContestNotification


class ContestNotificationSerializer(serializers.ModelSerializer):
    contest_url = serializers.CharField(source="url")

    class Meta:
        model = ContestNotification
        fields = [
            "id",
            "url",
            "contest",
            "subscription",
            "is_notified",
            "created_at",
            "updated_at",
        ]
