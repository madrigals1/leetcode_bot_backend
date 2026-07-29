from rest_framework import serializers


class IamSerializer(serializers.Serializer):
    telegram_username = serializers.CharField(
        max_length=32, help_text="Telegram @username of the user"
    )
    leetcode_username = serializers.CharField(
        max_length=30, help_text="LeetCode username to claim"
    )
    chat_id = serializers.CharField(
        max_length=255, help_text="Telegram chat ID where the claim was made"
    )
