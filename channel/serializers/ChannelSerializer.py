from rest_framework import serializers

from channel.models import Channel


class ChannelSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Channel
        fields = [
            "id",
            "url",
            "chat_id",
            "user_limit",
            "created_at",
            "updated_at",
        ]
