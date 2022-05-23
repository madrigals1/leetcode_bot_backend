from random import choices

from rest_framework import serializers

from channel import types


class ChannelKeySerializer(serializers.Serializer):
    chat_id = serializers.CharField()
    provider = serializers.ChoiceField(choices=types.CHANNEL__PROVIDERS)
