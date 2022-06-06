from rest_framework import serializers

from contest.models import Contest


class ContestSerializer(serializers.ModelSerializer):
    contest_url = serializers.CharField(source="url")

    class Meta:
        model = Contest
        fields = [
            "id",
            "url",
            "name",
            "contest_url",
            "start_time",
            "end_time",
            "duration",
            "site",
            "in_24_hours",
            "status",
            "created_at",
            "updated_at",
        ]
