import logging

from django.db.models import F, Window
from django.db.models.functions import RowNumber
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response

from channel.models import Channel, ChannelUser
from daily_stats.services import earliest_90d_solved_subquery
from leetcode.services import refresh_user
from meta.errors import (
    ErrorCode,
    ErrorResponse,
    UserNotFoundInChannel,
    UserNotFoundInDatabase,
)
from meta.views import CustomModelViewSet
from user.models import User, UserTrack
from user.serializers import (
    ChannelUserCreateResponseSerializer,
    ChannelUserCreateSerializer,
    ChannelUserRemoveResponseSerializer,
    UserRatingSerializer,
    UserSerializer,
    UserUpdateSerializer,
)

logger = logging.getLogger(__name__)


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
        else:
            queryset = queryset.annotate(
                earliest_90d_solved=earliest_90d_solved_subquery()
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
            try:
                return User.objects.get(username=pk)
            except User.DoesNotExist:
                raise UserNotFoundInDatabase(f"User '{pk}' does not exist")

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
        except Exception:
            logger.exception("Failed to refresh user '%s'", user.username)
            return ErrorResponse(
                ErrorCode.USER_REFRESH_FAILED,
                http_status=status.HTTP_400_BAD_REQUEST,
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

            if not relationship_created:
                return ErrorResponse(
                    ErrorCode.USER_ALREADY_IN_CHANNEL,
                    reason=f"User '{username}' is already in channel {chat_id}",
                    http_status=status.HTTP_409_CONFLICT,
                )

            # Prepare response data
            response_data = {
                "message": f"User '{username}' added to channel {chat_id}",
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
                status=status.HTTP_201_CREATED,
            )
        except Exception:
            logger.exception("Failed to add user '%s' to channel %s", username, chat_id)
            return ErrorResponse(
                ErrorCode.ADD_USER_TO_CHANNEL_FAILED,
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR,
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
            raise UserNotFoundInDatabase(
                f"User with username '{username}' does not exist."
            )

        # Check if channel exists
        try:
            channel = Channel.objects.get(chat_id=chat_id)
        except Channel.DoesNotExist:
            return ErrorResponse(
                ErrorCode.CHANNEL_NOT_FOUND,
                reason=f"Channel with chat_id '{chat_id}' does not exist.",
                http_status=status.HTTP_404_NOT_FOUND,
            )

        # Try to remove ChannelUser relationship
        try:
            channel_user = ChannelUser.objects.get(user=user, channel=channel)
        except ChannelUser.DoesNotExist:
            raise UserNotFoundInChannel(
                f"User '{username}' is not in channel {chat_id}"
            )

        channel_user.delete()

        deleted_tracks, _ = UserTrack.objects.filter(
            leetcode_username=user.username, chat_id=chat_id
        ).delete()

        # Prepare response data
        response_data = {
            "message": f"User '{username}' removed from channel {chat_id}",
            "user_id": user.pk,
            "channel_id": channel.pk,
            "relationship_removed": True,
            "tracks_removed": deleted_tracks,
        }

        # Serialize response
        response_serializer = ChannelUserRemoveResponseSerializer(response_data)

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK,
        )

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
        except Exception:
            logger.exception("Failed to retrieve avatar for user '%s'", user.username)
            return ErrorResponse(
                ErrorCode.AVATAR_RETRIEVAL_FAILED,
                http_status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
