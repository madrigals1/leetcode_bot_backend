from user.serializers import UserSerializer


class UserUsernameOnlySerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        fields = ["username"]
