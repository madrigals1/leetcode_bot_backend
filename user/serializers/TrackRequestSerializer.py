from rest_framework import serializers


class TrackRequestSerializer(serializers.Serializer):
    telegram_username = serializers.CharField(
        max_length=32, help_text="Telegram @username of the user"
    )
    leetcode_username = serializers.CharField(
        max_length=30, help_text="LeetCode username to track"
    )
