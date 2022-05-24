from subscription.serializers import SubscriptionSerializer

from .ChannelSerializer import ChannelSerializer


class ChannelReadOnlySerializer(ChannelSerializer):
    subscriptions = SubscriptionSerializer(many=True)
