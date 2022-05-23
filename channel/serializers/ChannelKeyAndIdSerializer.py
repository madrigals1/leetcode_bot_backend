from rest_framework import serializers

from .ChannelKeySerializer import ChannelKeySerializer


class ChannelKeyAndIdSerializer(ChannelKeySerializer):
    id = serializers.IntegerField()
