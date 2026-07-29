from django.db.models import F, Window
from django.db.models.functions import RowNumber
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response

from channel.models import Channel, ChannelUser
from leetcode.services import refresh_user
from meta.views import CustomModelViewSet
from user.models import TelegramUserClaim, User
from user.serializers import (
    ChannelUserCreateResponseSerializer,
    ChannelUserCreateSerializer,
    ChannelUserRemoveResponseSerializer,
    IamResponseSerializer,
    IamSerializer,
    UserRatingSerializer,
    UserSerializer,
    UserUpdateSerializer,
)


class UserViewSet(CustomModelViewSet):
    filterset_fields = ["channel_users__channel_id", "channel_users__channel__chat_id"]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    ordering_fields = ["username", "solved", "solved_cml", "created_at", "updated_at"]
    ordering = ["-solved", "username"]  # Default ordering

    def get_queryset(self):
        """Optimize queryset based on filtering with elegant ordering support"""
        # Get base queryset
        queryset = User.objects.all()

        # Check if filtering by channel
        is_channel_filtered = self.request and (
            "channel_users__channel_id" in self.request.query_params
            or "channel_users__channel__chat_id" in self.request.query_params
        )

        if is_channel_filtered:
            # Optimize fields for UserRatingSerializer
            queryset = queryset.only("id", "username", "solved", "solved_cml")

            # Get ordering from query params or use default
            ordering = self.request.query_params.get("ordering", "-solved,username")
            order_fields = [field.strip() for field in ordering.split(",")]

            # Convert to Window ordering format
            window_ordering = []
            for field in order_fields:
                if field.startswith("-"):
                    window_ordering.append(F(field[1:]).desc())
                else:
                    window_ordering.append(F(field).asc())

            # Add placement annotation
            queryset = queryset.annotate(
                placement=Window(
                    expression=RowNumber(),
                    order_by=window_ordering,
                )
            )

        # Apply ordering (will be handled by OrderingFilter)
        return queryset

    def get_serializer_class(self):
        """
        Use UserUpdateSerializer for PATCH and PUT methods.
        Use UserRatingSerializer when filtering by channel.
        Use UserSerializer for all other methods.
        """
        if self.action in ["update", "partial_update"]:
            return UserUpdateSerializer

        # Use limited serializer when filtering by channel
        if self.request and (
            "channel_users__channel_id" in self.request.query_params
            or "channel_users__channel__chat_id" in self.request.query_params
        ):
            return UserRatingSerializer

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
        url_path="add-to-channel",
        serializer_class=ChannelUserCreateSerializer,
    )
    def add_to_channel(self, request):
        """
        Add a user to a channel by username and chat_id.

        Creates user and/or channel if they don't exist.
        Returns 201 if relationship is newly created, 200 if already exists.
        """
        # Validate input data
        serializer = ChannelUserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        chat_id = serializer.validated_data["chat_id"]

        # Get or create user (auto-creates if username doesn't exist)
        user, user_created = User.objects.get_or_create(username=username)

        # Get or create channel (auto-creates if chat_id doesn't exist)
        channel, channel_created = Channel.objects.get_or_create(chat_id=chat_id)

        # Get or create ChannelUser relationship (idempotent operation)
        try:
            channel_user, relationship_created = ChannelUser.objects.get_or_create(
                user=user, channel=channel
            )

            # Determine success message based on what was created
            if relationship_created:
                action = "added to"
            else:
                action = "already in"

            # Prepare response data
            response_data = {
                "message": f"User '{username}' {action} channel {chat_id}",
                "channel_user_id": channel_user.pk,
                "user_id": user.pk,
                "channel_id": channel.pk,
                "relationship_created": relationship_created,
                "user_created": user_created,
                "channel_created": channel_created,
            }

            # Serialize response
            response_serializer = ChannelUserCreateResponseSerializer(response_data)

            return Response(
                response_serializer.data,
                status=(
                    status.HTTP_201_CREATED
                    if relationship_created
                    else status.HTTP_200_OK
                ),
            )
        except Exception as e:
            return Response(
                {"error": f"Failed to add user to channel: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(
        methods=["post"],
        detail=False,
        url_path="remove-from-channel",
        serializer_class=ChannelUserCreateSerializer,
    )
    def remove_from_channel(self, request):
        """
        Remove a user from a channel by username and chat_id.

        Returns 200 if relationship was removed, 404 if relationship didn't exist.
        """
        # Validate input data
        serializer = ChannelUserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        chat_id = serializer.validated_data["chat_id"]

        # Check if user exists
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response(
                {"error": f"User with username '{username}' does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Check if channel exists
        try:
            channel = Channel.objects.get(chat_id=chat_id)
        except Channel.DoesNotExist:
            return Response(
                {"error": f"Channel with chat_id '{chat_id}' does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Try to remove ChannelUser relationship
        try:
            channel_user = ChannelUser.objects.get(user=user, channel=channel)
            channel_user.delete()
            relationship_removed = True
            message = f"User '{username}' removed from channel {chat_id}"
        except ChannelUser.DoesNotExist:
            relationship_removed = False
            message = f"User '{username}' was not in channel {chat_id}"

        # Prepare response data
        response_data = {
            "message": message,
            "user_id": user.pk,
            "channel_id": channel.pk,
            "relationship_removed": relationship_removed,
        }

        # Serialize response
        response_serializer = ChannelUserRemoveResponseSerializer(response_data)

        return Response(
            response_serializer.data,
            status=(
                status.HTTP_200_OK
                if relationship_removed
                else status.HTTP_404_NOT_FOUND
            ),
        )

    @action(
        methods=["post"],
        detail=False,
        url_path="iam",
        serializer_class=IamSerializer,
    )
    def iam(self, request):
        serializer = IamSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        telegram_username = serializer.validated_data["telegram_username"]
        leetcode_username = serializer.validated_data["leetcode_username"]
        chat_id = serializer.validated_data["chat_id"]

        user, user_created = User.objects.get_or_create(username=leetcode_username)

        claim, claim_created = TelegramUserClaim.objects.update_or_create(
            telegram_username=telegram_username,
            defaults={
                "leetcode_username": leetcode_username,
                "chat_id": chat_id,
            },
        )

        channel, channel_created = Channel.objects.get_or_create(chat_id=chat_id)
        ChannelUser.objects.get_or_create(user=user, channel=channel)

        response_data = {
            "message": (
                f"Telegram user @{telegram_username} is now associated with "
                f"LeetCode user '{leetcode_username}'"
            ),
            "telegram_username": telegram_username,
            "leetcode_username": leetcode_username,
            "chat_id": chat_id,
            "claim_created": claim_created,
        }

        response_serializer = IamResponseSerializer(response_data)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED if claim_created else status.HTTP_200_OK,
        )

    @action(
        methods=["get"],
        detail=False,
        url_path="rank",
    )
    def rank(self, request):
        chat_id = request.query_params.get("chat_id")
        if not chat_id:
            return Response(
                {"error": "chat_id query parameter is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        leetcode_usernames = TelegramUserClaim.objects.filter(
            chat_id=chat_id
        ).values_list("leetcode_username", flat=True)

        users = User.objects.filter(username__in=leetcode_usernames).order_by(
            "-solved", "username"
        )

        placement = 1
        ranked_users = []
        for user in users:
            ranked_users.append(
                {
                    "placement": placement,
                    "username": user.username,
                    "solved": user.solved,
                    "solved_cml": user.solved_cml,
                }
            )
            placement += 1

        return Response(ranked_users, status=status.HTTP_200_OK)

    @action(
        methods=["get"],
        detail=True,
        url_path="avatar",
    )
    def avatar(self, request, pk=None):
        """
        Get user avatar from LeetCode profile data.

        Returns the userAvatar field from user.data.profile.userAvatar
        """
        user = self.get_object()

        try:
            # Access the userAvatar from the nested data structure
            avatar_url = user.data.get("profile", {}).get("userAvatar", "")

            if not avatar_url:
                return Response(
                    {
                        "message": f"No avatar found for user '{user.username}'",
                        "avatar": None,
                    },
                    status=status.HTTP_404_NOT_FOUND,
                )

            return Response(
                {
                    "message": f"Avatar retrieved for user '{user.username}'",
                    "avatar": avatar_url,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as e:
            return Response(
                {"error": f"Failed to retrieve avatar: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
