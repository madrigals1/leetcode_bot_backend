from rest_framework import serializers

from daily_stats import types

from .StatisticsUserSerializer import StatisticsUserSerializer


class StatisticsResponseSerializer(serializers.Serializer):
    period = serializers.ChoiceField(
        choices=[label for label, _ in types.PERIOD__LABELS], read_only=True
    )
    from_date = serializers.DateField(read_only=True)
    to_date = serializers.DateField(read_only=True)
    users = StatisticsUserSerializer(many=True, read_only=True)
