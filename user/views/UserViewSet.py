from django.db.models import F, Window
from django.db.models.functions import RowNumber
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
    UserLimitedSerializer,
    UserRatingSerializer,
    UserSerializer,
    UserUpdateSerializer,
    UserUsernameOnlySerializer,
)


class UserViewSet(CustomModelViewSet):
    queryset = User.objects.order_by("-solved")
    serializer_class = UserSerializer
    filterset_fields = ["channel_users__channel_id", "channel_users__channel__chat_id"]

    def get_queryset(self):
        """Optimize queryset based on filtering"""
        queryset = User.objects.order_by("-solved")

        # Optimize fields when filtering by channel
        if self.request and (
            "channel_users__channel_id" in self.request.query_params
            or "channel_users__channel__chat_id" in self.request.query_params
        ):
            # Only fetch fields needed for UserLimitedSerializer
            queryset = queryset.only("id", "username", "solved")

        return queryset

    def get_serializer_class(self):
        """
        Use UserUpdateSerializer for PATCH and PUT methods.
        Use UserLimitedSerializer when filtering by channel.
        Use UserSerializer for all other methods.
        """
        if self.action in ["update", "partial_update"]:
            return UserUpdateSerializer

        # Use limited serializer when filtering by channel
        if self.request and (
            "channel_users__channel_id" in self.request.query_params
            or "channel_users__channel__chat_id" in self.request.query_params
        ):
            return UserLimitedSerializer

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
        methods=["get"],
        detail=False,
        url_path="rating",
    )
    def rating(self, request):
        """
        Get all users sorted by solved count in descending order.
        Returns placement, username and solved fields with pagination.
        """
        # Get all users ordered by solved count (descending) with placement
        # Only fetch username and solved fields for optimization
        users = (
            User.objects.only("username", "solved")
            .annotate(
                placement=Window(
                    expression=RowNumber(),
                    order_by=[
                        F("solved").desc(),
                        F("username"),
                    ],  # Secondary sort by username for consistent ordering
                )
            )
            .order_by("-solved", "username")
        )

        # Apply pagination
        page = self.paginate_queryset(users)
        if page is not None:
            serializer = UserRatingSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        # Fallback if pagination is not available
        serializer = UserRatingSerializer(users, many=True)
        return Response(serializer.data)
