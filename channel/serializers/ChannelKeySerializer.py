from rest_framework import serializers


class ChannelKeySerializer(serializers.Serializer):
    chat_id = serializers.CharField()
