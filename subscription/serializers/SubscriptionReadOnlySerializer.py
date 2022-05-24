from channel.serializers import ChannelSerializer

from .SubscriptionSerializer import SubscriptionSerializer


class SubscriptionReadOnlySerializer(SubscriptionSerializer):
    channel = ChannelSerializer()
