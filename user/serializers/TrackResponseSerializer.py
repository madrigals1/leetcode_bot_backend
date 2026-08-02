from rest_framework import serializers


class TrackResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    telegram_username = serializers.CharField()
    leetcode_username = serializers.CharField()
    chat_id = serializers.CharField()
    track_created = serializers.BooleanField()
    track_updated = serializers.BooleanField()
