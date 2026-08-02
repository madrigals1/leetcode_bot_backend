from rest_framework import serializers


class AdminDataSerializer(serializers.Serializer):
    total_users = serializers.IntegerField()
    total_channels = serializers.IntegerField()
    total_channel_users = serializers.IntegerField()
    total_tracks = serializers.IntegerField()
    total_subscriptions = serializers.IntegerField()
    total_contests = serializers.IntegerField()
    total_contest_notifications = serializers.IntegerField()
    oldest_updated_user = serializers.CharField(allow_null=True)
    oldest_updated_at = serializers.DateTimeField(allow_null=True)
    scheduled_jobs = serializers.ListField(
        child=serializers.DictField(),
    )


class AdminForceRefreshRequestSerializer(serializers.Serializer):
    username = serializers.CharField()
