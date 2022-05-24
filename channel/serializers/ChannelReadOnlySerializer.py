from rest_framework import serializers

from subscription.serializers import SubscriptionSerializer

from .ChannelSerializer import ChannelSerializer


class ChannelReadOnlySerializer(serializers.ModelSerializer):
    subscriptions = SubscriptionSerializer(many=True)

    class Meta:
        model = ChannelSerializer.Meta.model
        fields = ChannelSerializer.Meta.fields + ["subscriptions"]
