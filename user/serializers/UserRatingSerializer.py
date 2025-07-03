from rest_framework import serializers

from user.models import User


class UserRatingSerializer(serializers.ModelSerializer):
    placement = serializers.IntegerField(read_only=True)

    class Meta:
        model = User
        fields = ["placement", "username", "solved"]
