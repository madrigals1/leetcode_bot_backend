from rest_framework import serializers

from channel.models import Channel, ChannelUser
from subscription.serializers import SubscriptionSerializer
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
            "subscriptions",
            "created_at",
            "updated_at",
        ]


class ChannelReadOnlySerializer(serializers.ModelSerializer):
    subscriptions = SubscriptionSerializer(many=True)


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
