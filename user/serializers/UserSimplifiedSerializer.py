from rest_framework import serializers

from user.models import User


class UserSimplifiedSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "solved", "solved_cml"]
        read_only_fields = fields
