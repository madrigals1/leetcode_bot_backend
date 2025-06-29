from django.shortcuts import get_object_or_404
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
    UserUsernameOnlySerializer,
)


class UserViewSet(CustomModelViewSet):
    queryset = User.objects.order_by("-solved")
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

    @action(
        methods=["get"],
        detail=False,
        url_path="username-only",
        serializer_class=UserUsernameOnlySerializer,
    )
    def username_only(self, request, pk=None):
        usernames = User.objects.only("username", "id")
        serializer = UserUsernameOnlySerializer(usernames, many=True)
        return Response(data=serializer.data, status=status.HTTP_200_OK)

    @action(
        methods=["post"],
        detail=False,
        url_path="by-username",
        serializer_class=UserUsernameOnlySerializer,
    )
    def by_username(self, request, pk=None):
        serializer = UserUsernameOnlySerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)

        username = serializer.data.get("username")
        if not username:
            return Response(
                {"error": "username parameter is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = get_object_or_404(User, username=username)
        serializer = UserSerializer(user, context={"request": request})
        return Response(data=serializer.data, status=status.HTTP_200_OK)
