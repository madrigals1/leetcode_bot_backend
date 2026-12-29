from collections import defaultdict
from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter
from rest_framework.response import Response

from channel.models import Channel, ChannelUser
from channel.serializers import (
    ChannelUserNestedReadOnlySerializer,
    ChannelUserReadOnlySerializer,
    ChannelUserSerializer,
    ChannelUserSimplifiedSerializer,
)
from daily_stats import types as statistics_types
from daily_stats.models import DailyStat
from daily_stats.serializers import StatisticsResponseSerializer
from meta.errors import ErrorCode, ErrorResponse, UserNotFoundInDatabase
from meta.views import CustomModelViewSet
from user.models import User, UserTrack
from user.serializers import (
    RankRequestSerializer,
    RankResponseSerializer,
    TrackRequestSerializer,
    TrackResponseSerializer,
)


class ChannelUserViewSet(CustomModelViewSet):
    queryset = (
        ChannelUser.objects.select_related("channel", "user")
        .prefetch_related("channel__subscriptions")
        .order_by("-user__solved")
    )
    serializer_class = ChannelUserSerializer
    serializer_classes = {
        "list": ChannelUserReadOnlySerializer,
        "retrieve": ChannelUserReadOnlySerializer,
    }
    filter_backends = [OrderingFilter]
    ordering_fields = [
        "user__solved",
        "user__solved_cml",
        "user__solved_last_day",
        "user__solved_last_7_days",
        "user__solved_last_14_days",
        "user__solved_last_30_days",
        "user__solved_last_90_days",
        "user__solved_last_365_days",
        "user__current_streak",
        "user__longest_streak",
        "user__active_days_last_30",
        "user__username",
        "created_at",
    ]
    ordering = ["-user__solved"]

    def get_object(self):
        pk = self.kwargs.get("pk")
        if pk and not pk.isdigit():
            filters = {"user__username": pk}
            if self.kwargs.get("channel_chat_id"):
                filters["channel__chat_id"] = self.kwargs["channel_chat_id"]
            try:
                return ChannelUser.objects.get(**filters)
            except ChannelUser.DoesNotExist:
                raise UserNotFoundInDatabase(
                    f"ChannelUser matching {filters} does not exist"
                )
        return super().get_object()

    def get_serializer_class(self):
        if self.kwargs.get("channel_chat_id"):
            return ChannelUserNestedReadOnlySerializer
        return super().get_serializer_class()

    def get_queryset(self):
        queryset = super().get_queryset()
        channel_chat_id = self.kwargs.get("channel_chat_id")
        if channel_chat_id:
            queryset = queryset.filter(channel__chat_id=channel_chat_id)
        user_pk = self.kwargs.get("user_pk")
        if user_pk:
            queryset = queryset.filter(user_id=user_pk)
        return queryset

    def create(self, request, *args, **kwargs):
        channel_chat_id = self.kwargs.get("channel_chat_id")
        if channel_chat_id:
            from channel.models import Channel

            channel = Channel.objects.filter(chat_id=channel_chat_id).first()
            if channel:
                request.data["channel"] = channel.id
        user_pk = self.kwargs.get("user_pk")
        if user_pk:
            request.data["user"] = user_pk
        return super().create(request, *args, **kwargs)

    @action(
        detail=False,
        methods=["post"],
        url_path="track",
        serializer_class=TrackRequestSerializer,
    )
    def track(self, request, channel_chat_id=None):
        serializer = TrackRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        telegram_username = serializer.validated_data["telegram_username"]
        leetcode_username = serializer.validated_data["leetcode_username"]

        user, user_created = User.objects.get_or_create(username=leetcode_username)

        existing_track = UserTrack.objects.filter(
            telegram_username=telegram_username, chat_id=channel_chat_id
        ).first()

        if existing_track:
            if existing_track.leetcode_username == leetcode_username:
                return ErrorResponse(
                    ErrorCode.USER_ALREADY_TRACKED,
                    reason=f"Telegram user @{telegram_username} is already being tracked",
                    http_status=status.HTTP_409_CONFLICT,
                )
            existing_track.leetcode_username = leetcode_username
            existing_track.save()
            track_created = False
            track_updated = True
        else:
            UserTrack.objects.create(
                telegram_username=telegram_username,
                chat_id=channel_chat_id,
                leetcode_username=leetcode_username,
            )
            track_created = True
            track_updated = False

        channel, channel_created = Channel.objects.get_or_create(
            chat_id=channel_chat_id
        )
        ChannelUser.objects.get_or_create(user=user, channel=channel)

        response_data = {
            "message": (
                f"Telegram user @{telegram_username} is now associated with "
                f"LeetCode user '{leetcode_username}'"
            ),
            "telegram_username": telegram_username,
            "leetcode_username": leetcode_username,
            "chat_id": channel_chat_id,
            "track_created": track_created,
            "track_updated": track_updated,
        }

        response_serializer = TrackResponseSerializer(response_data)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )

    @action(
        detail=False,
        methods=["post"],
        url_path="rank",
        serializer_class=RankRequestSerializer,
    )
    def rank(self, request, channel_chat_id=None):
        serializer = RankRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        telegram_username = serializer.validated_data["telegram_username"]

        my_track = UserTrack.objects.filter(
            chat_id=channel_chat_id, telegram_username=telegram_username
        ).first()
        if not my_track:
            return ErrorResponse(
                ErrorCode.TELEGRAM_USER_HAS_NO_TRACK,
                http_status=status.HTTP_404_NOT_FOUND,
            )

        channel = Channel.objects.filter(chat_id=channel_chat_id).first()
        if not channel:
            return ErrorResponse(
                ErrorCode.CHANNEL_NOT_FOUND,
                http_status=status.HTTP_404_NOT_FOUND,
            )

        users = list(
            User.objects.filter(channel_users__channel=channel).order_by(
                "-solved", "username"
            )
        )

        my_placement = None
        nearest_above = None
        my_solved = None
        my_solved_cml = None
        my_last_refreshed = None
        for index, user in enumerate(users):
            if user.username == my_track.leetcode_username:
                my_placement = index + 1
                my_solved = user.solved
                my_solved_cml = user.solved_cml
                my_last_refreshed = user.updated_at
                if index > 0:
                    prev = users[index - 1]
                    nearest_above = {
                        "username": prev.username,
                        "solved": prev.solved,
                        "solved_cml": prev.solved_cml,
                    }
                break

        solved_to_next = nearest_above["solved"] - my_solved if nearest_above else 0

        response_serializer = RankResponseSerializer(
            data={
                "leetcode_username": my_track.leetcode_username,
                "solved": my_solved,
                "solved_cml": my_solved_cml,
                "placement": my_placement,
                "nearest_above": nearest_above,
                "solved_to_next": solved_to_next,
                "last_refreshed": my_last_refreshed,
            }
        )
        response_serializer.is_valid()
        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"])
    def simplified(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        serializer = ChannelUserSimplifiedSerializer(
            page if page else queryset, many=True, context={"request": request}
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    @action(
        detail=False,
        methods=["get"],
        url_path="statistics",
    )
    def statistics(self, request, channel_chat_id=None):
        period = request.query_params.get("period", statistics_types.PERIOD__DEFAULT)
        if period not in statistics_types.PERIOD__DAYS:
            return ErrorResponse(
                ErrorCode.INVALID_PERIOD,
                reason=(
                    "Period must be one of "
                    f"{', '.join(statistics_types.PERIOD__DAYS)}"
                ),
                http_status=status.HTTP_400_BAD_REQUEST,
            )

        channel = Channel.objects.filter(chat_id=channel_chat_id).first()
        if not channel:
            return ErrorResponse(
                ErrorCode.CHANNEL_NOT_FOUND,
                http_status=status.HTTP_404_NOT_FOUND,
            )

        to_date = timezone.localdate()
        from_date = to_date - timedelta(days=statistics_types.PERIOD__DAYS[period] - 1)

        daily_stats = (
            DailyStat.objects.filter(
                user__channel_users__channel=channel,
                date__gte=from_date,
                date__lte=to_date,
            )
            .select_related("user")
            .order_by("user__username", "date")
        )

        stats_by_username = defaultdict(list)
        for daily_stat in daily_stats:
            stats_by_username[daily_stat.user.username].append(daily_stat)

        channel_users = User.objects.filter(channel_users__channel=channel).order_by(
            "-solved", "username"
        )

        users = []
        for index, user in enumerate(channel_users):
            points = stats_by_username.get(user.username, [])
            users.append(
                {
                    "username": user.username,
                    "solved": user.solved,
                    "solved_cml": user.solved_cml,
                    "placement": index + 1,
                    "solved_in_period": (
                        points[-1].solved - points[0].solved if points else 0
                    ),
                    "points": points,
                }
            )

        response_serializer = StatisticsResponseSerializer(
            {
                "period": period,
                "from_date": from_date,
                "to_date": to_date,
                "users": users,
            },
            context={"request": request, "chat_id": channel_chat_id},
        )
        return Response(response_serializer.data, status=status.HTTP_200_OK)
