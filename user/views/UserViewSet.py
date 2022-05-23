from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from channel.models import ChannelUser
from meta.views import CustomModelViewSet
from user.models import User
from user.serializers import (
    UserCountRequestSerializer,
    UserCountResponseSerializer,
    UserSerializer,
)


class UserViewSet(CustomModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    @action(
        methods=["post"],
        detail=False,
        url_path="count",
        serializer_class=UserCountRequestSerializer,
    )
    def count(self, request, pk=None):
        serializer = UserCountRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        channel_id = serializer.data.get("channel_id")

        count = (
            User.objects.count()
            if not channel_id
            else ChannelUser.objects.filter(channel_id=channel_id).count()
        )
        serializer = UserCountResponseSerializer(data={"count": count})
        serializer.is_valid(raise_exception=True)

        return Response(data=serializer.data, status=status.HTTP_200_OK)
