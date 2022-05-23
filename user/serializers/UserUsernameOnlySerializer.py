from rest_framework import serializers


class UserUsernameOnlySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
