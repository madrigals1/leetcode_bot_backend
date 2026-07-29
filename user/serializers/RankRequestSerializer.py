from rest_framework import serializers


class RankRequestSerializer(serializers.Serializer):
    telegram_username = serializers.CharField(
        max_length=32, help_text="Telegram @username"
    )
