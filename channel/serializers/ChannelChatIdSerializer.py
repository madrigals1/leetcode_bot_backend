from rest_framework import serializers


class ChannelChatIdSerializer(serializers.Serializer):
    """Serializer for channel chat_id operations"""

    chat_id = serializers.CharField(
        max_length=255, required=True, help_text="The Telegram chat ID of the channel"
    )
