from rest_framework import serializers

from subscription import types


class SubscriptionTypeSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=types.SUBSCRIPTION__TYPES)
