from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from channel.models import ChannelUser
from leetcode.services import refresh_user
from meta.views import CustomModelViewSet
from user.models import User
from user.serializers import (
    UserCountRequestSerializer,
    UserCountResponseSerializer,
    UserSerializer,
    UserUpdateSerializer,
    UserUsernameOnlySerializer,
)


class UserViewSet(CustomModelViewSet):
    queryset = User.objects.order_by("-solved")
    serializer_class = UserSerializer

    def get_serializer_class(self):
        """
        Use UserUpdateSerializer for PATCH and PUT methods.
        Use UserSerializer for all other methods.
        """
        if self.action in ["update", "partial_update"]:
            return UserUpdateSerializer
        return UserSerializer

    def get_object(self):
        """
        Override to support both ID and username lookups.
        If pk is numeric, treat as ID. Otherwise, treat as username.
        """

        pk = self.kwargs.get("pk")

        # Check if pk is numeric (ID) or string (username)
        if pk and pk.isdigit():
            # Use ID lookup
            return super().get_object()
        else:
            # Use username lookup
            return get_object_or_404(User, username=pk)

    @action(
        methods=["get"],
        detail=True,
        url_path="refresh",
    )
    def refresh(self, request, pk=None):
        """
        Refresh user data from LeetCode.
        """
        user = self.get_object()

        try:
            refreshed_user = refresh_user(user, should_save=True)
            serializer = UserSerializer(refreshed_user, context={"request": request})
            return Response(
                {
                    "message": f"User '{user.username}' refreshed successfully",
                    "user": serializer.data,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            return Response(
                {"error": f"Failed to refresh user: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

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
