from rest_framework import serializers


class ChannelUserCreateSerializer(serializers.Serializer):
    """Serializer for creating ChannelUser relationships"""

    username = serializers.CharField(
        max_length=30, help_text="Username of the user to add to channel"
    )
    chat_id = serializers.CharField(
        max_length=255, help_text="Telegram chat ID of the channel to add user to"
    )
