from rest_framework import serializers

from channel.serializers import ChannelSerializer
from subscription.models import Subscription


class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = [
            "id",
            "url",
            "channel",
            "type",
            "created_at",
            "updated_at",
        ]


class SubscriptionReadOnlySerializer(serializers.ModelSerializer):
    channel = ChannelSerializer()
