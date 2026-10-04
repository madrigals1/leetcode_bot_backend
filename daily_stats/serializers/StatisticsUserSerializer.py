from rest_framework import serializers

from .DailyStatSerializer import DailyStatSerializer


class StatisticsUserSerializer(serializers.Serializer):
    username = serializers.CharField(read_only=True)
    solved = serializers.IntegerField(read_only=True)
    solved_cml = serializers.FloatField(read_only=True)
    placement = serializers.IntegerField(read_only=True)
    solved_in_period = serializers.IntegerField(read_only=True)
    points = DailyStatSerializer(many=True, read_only=True)
