from rest_framework import serializers

from channel.serializers import ChannelSerializer


class SubscriptionReadOnlySerializer(serializers.ModelSerializer):
    channel = ChannelSerializer()
