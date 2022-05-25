from rest_framework import serializers

from subscription import types


class SubscriptionTypeAndChannelSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=types.SUBSCRIPTION__TYPES)
    channel = serializers.IntegerField()
