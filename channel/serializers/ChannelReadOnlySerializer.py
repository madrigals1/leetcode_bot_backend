from rest_framework import serializers

from subscription.serializers import SubscriptionSerializer


class ChannelReadOnlySerializer(serializers.ModelSerializer):
    subscriptions = SubscriptionSerializer(many=True)
