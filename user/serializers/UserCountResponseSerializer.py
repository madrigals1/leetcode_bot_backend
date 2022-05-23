from rest_framework import serializers


class UserCountResponseSerializer(serializers.Serializer):
    count = serializers.IntegerField()
