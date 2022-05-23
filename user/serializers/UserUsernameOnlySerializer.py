from rest_framework import serializers


class UserUsernameOnlySerializer(serializers.Serializer):
    username = serializers.CharField()
