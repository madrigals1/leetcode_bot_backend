from django.db import IntegrityError
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from channel.models import Channel, ChannelUser
from channel.serializers import (
    ChannelKeyAndIdSerializer,
    ChannelKeySerializer,
    ChannelSerializer,
)
from channel.serializers.ChannelReadOnlySerializer import ChannelReadOnlySerializer
from leetcode.graphql.exceptions import (
    LeetcodeUnknownException,
    LeetcodeUserDoesNotExist,
)
from leetcode.services import refresh_user
from meta.views import CustomModelViewSet
from subscription.models.Subscription import Subscription
from subscription.serializers import SubscriptionTypeSerializer
from subscription.serializers.SubscriptionSerializer import SubscriptionSerializer
from user.models import User
from user.serializers import UserBulkAddSerializer, UserUsernameOnlySerializer
from user.serializers.UserSerializer import UserSerializer


class ChannelViewSet(CustomModelViewSet):
    queryset = Channel.objects.prefetch_related("subscriptions")
    serializer_class = ChannelSerializer
    lookup_field = "chat_id"
    serializer_classes = {
        "list": ChannelReadOnlySerializer,
        "retrieve": ChannelReadOnlySerializer,
    }

    @action(
        methods=["post"],
        detail=False,
        url_path="find-channel",
        serializer_class=ChannelKeySerializer,
    )
    def find_channel(self, request, pk=None):
        serializer = ChannelKeySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        chat_id = serializer.data["chat_id"]

        try:
            channel = Channel.objects.get(chat_id=chat_id)
            channel_serializer = ChannelSerializer(
                channel, context={"request": request}
            )
            return Response(data=channel_serializer.data, status=status.HTTP_200_OK)
        except Channel.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

    @action(
        methods=["get"],
        detail=False,
        url_path="keys-only",
        serializer_class=ChannelKeyAndIdSerializer,
    )
    def only_keys(self, request, pk=None):
        channels = Channel.objects.only("id", "chat_id")
        serializer = ChannelKeyAndIdSerializer(channels, many=True)

        return Response(data=serializer.data, status=status.HTTP_200_OK)

    @action(
        methods=["get"],
        detail=True,
        url_path="refresh",
        serializer_class=None,
    )
    def refresh(self, request, pk=None):
        channel = Channel.objects.prefetch_related("channel_users__user").get(
            chat_id=pk
        )

        for index, channel_user in enumerate(channel.channel_users.all()):
            try:
                refresh_user(channel_user.user, index)
            except LeetcodeUserDoesNotExist:
                continue

        return Response(
            data={"detail": "Channel is refreshed"}, status=status.HTTP_200_OK
        )

    @action(
        methods=["get"],
        detail=True,
        url_path="clear",
        serializer_class=None,
    )
    def clear(self, request, pk=None):
        ChannelUser.objects.filter(channel__chat_id=pk).delete()

        return Response(
            data={"detail": "Channel is cleared"}, status=status.HTTP_200_OK
        )

    @action(
        methods=["post"],
        detail=True,
        url_path="subscribe",
        serializer_class=SubscriptionTypeSerializer,
    )
    def subscribe(self, request, pk=None):
        serializer = SubscriptionTypeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            channel = Channel.objects.get(chat_id=pk)
            subscription = Subscription.objects.create(
                channel_id=channel.id, type=serializer.data["type"]
            )
            serializer = SubscriptionSerializer(
                subscription, context={"request": request}
            )

            return Response(data=serializer.data, status=status.HTTP_200_OK)
        except IntegrityError:
            return Response(
                data={"detail": "Already exists"}, status=status.HTTP_400_BAD_REQUEST
            )

    @action(
        methods=["post"],
        detail=True,
        url_path="unsubscribe",
        serializer_class=SubscriptionTypeSerializer,
    )
    def unsubscribe(self, request, pk=None):
        serializer = SubscriptionTypeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            channel = Channel.objects.get(chat_id=pk)
            subscription = Subscription.objects.get(
                channel_id=channel.id, type=serializer.data["type"]
            )
            subscription.delete()

            return Response(data={"detail": "Unsubscribed"}, status=status.HTTP_200_OK)
        except Subscription.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

    @action(
        methods=["post"],
        detail=True,
        url_path="bulk-add",
        serializer_class=UserBulkAddSerializer,
    )
    def bulk_add(self, request, pk=None):
        serializer = UserBulkAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        usernames = serializer.data["usernames"]
        messages = []
        channel = Channel.objects.get(chat_id=pk)

        for username in usernames:
            try:
                user, _ = User.objects.get_or_create(username=username)
                ChannelUser.objects.create(user=user, channel_id=channel.id)
                messages.append({"username": username, "detail": "success"})
            except IntegrityError:
                messages.append({"username": username, "detail": "alreadyExists"})
            except LeetcodeUserDoesNotExist as e:
                messages.append(
                    {"username": username, "detail": "leetcodeNotFoundUsername"}
                )
            except LeetcodeUnknownException as e:
                print(e)
                messages.append(
                    {"username": username, "detail": "leetcodeUnknownError"}
                )
            except Exception as e:
                print(e)
                messages.append({"username": username, "error": "unknownError"})

        return Response(data=messages, status=status.HTTP_200_OK)

    @action(
        methods=["post"],
        detail=True,
        url_path="find-user",
        serializer_class=UserUsernameOnlySerializer,
    )
    def find_user(self, request, pk=None):
        serializer = UserUsernameOnlySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.data["username"]
        channel = Channel.objects.get(chat_id=pk)
        channel_user_ids = ChannelUser.objects.filter(channel_id=channel.id).only(
            "user_id"
        )

        try:
            user = User.objects.get(
                username=username, channel_users__in=channel_user_ids
            )
            serializer = UserSerializer(user, context={"request": request})
            return Response(data=serializer.data, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

    @action(
        methods=["post"],
        detail=True,
        url_path="delete-user",
        serializer_class=UserUsernameOnlySerializer,
    )
    def delete_user(self, request, pk=None):
        serializer = UserUsernameOnlySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = serializer.data["username"]
        channel = Channel.objects.get(chat_id=pk)

        try:
            user = ChannelUser.objects.select_related("user").get(
                user__username=username, channel_id=channel.id
            )
            user.delete()
            return Response(
                data={"username": username, "detail": "success"},
                status=status.HTTP_200_OK,
            )
        except ChannelUser.DoesNotExist:
            return Response(
                data={"username": username, "detail": "does_not_exist"},
                status=status.HTTP_404_NOT_FOUND,
            )

    @action(
        methods=["get"],
        detail=True,
        url_path="fetch-users",
        serializer_class=None,
    )
    def fetch_users(self, request, pk=None):
        ordering = request.query_params.get("ordering", "-solved")
        channel = Channel.objects.get(chat_id=pk)
        channel_user_ids = ChannelUser.objects.filter(channel_id=channel.id).only("id")
        users = User.objects.filter(channel_users__in=channel_user_ids).order_by(
            ordering
        )
        serializer = UserSerializer(users, many=True, context={"request": request})

        return Response(data=serializer.data, status=status.HTTP_200_OK)

    @action(
        methods=["get"],
        detail=True,
        url_path="user-count",
        serializer_class=None,
    )
    def user_count(self, request, pk=None):
        channel = Channel.objects.get(chat_id=pk)
        channel_user_ids = ChannelUser.objects.filter(channel_id=channel.id).only("id")
        user_count = User.objects.filter(channel_users__in=channel_user_ids).count()
        return Response(data={"user_count": user_count}, status=status.HTTP_200_OK)
