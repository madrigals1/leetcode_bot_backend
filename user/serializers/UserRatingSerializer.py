from rest_framework import serializers

from user.models import User


class UserRatingSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["username", "solved"]
