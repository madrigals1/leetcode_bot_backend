from rest_framework import serializers

from channel.models import Channel, ChannelUser
from user.serializers import UserSerializer


class ChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Channel
        fields = [
            "id",
            "url",
            "chat_id",
            "provider",
            "user_limit",
            "created_at",
            "updated_at",
        ]


class ChannelUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChannelUser
        fields = [
            "id",
            "url",
            "channel",
            "user",
            "created_at",
            "updated_at",
        ]


class ChannelUserReadOnlySerializer(ChannelUserSerializer):
    channel = ChannelSerializer()
    user = UserSerializer()
