from rest_framework import serializers

from channel.models import Channel


class ChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Channel
        fields = [
            "id",
            "url",
            "chat_id",
            "provider",
            "user_limit",
            "subscriptions",
            "created_at",
            "updated_at",
        ]
