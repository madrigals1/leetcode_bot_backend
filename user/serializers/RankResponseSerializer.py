from rest_framework import serializers


class NearestAboveSerializer(serializers.Serializer):
    username = serializers.CharField()
    solved = serializers.IntegerField()
    solved_cml = serializers.FloatField()


class RankResponseSerializer(serializers.Serializer):
    leetcode_username = serializers.CharField()
    solved = serializers.IntegerField()
    solved_cml = serializers.FloatField()
    placement = serializers.IntegerField()
    nearest_above = NearestAboveSerializer(allow_null=True)
    solved_to_next = serializers.IntegerField()
    last_refreshed = serializers.DateTimeField()
