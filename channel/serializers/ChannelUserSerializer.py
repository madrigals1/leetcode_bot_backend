from rest_framework import serializers

from channel.models import ChannelUser


class ChannelUserSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = ChannelUser
        fields = ["id", "url", "channel", "user", "created_at", "updated_at"]
