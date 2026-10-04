from rest_framework import serializers

from daily_stats.models import DailyStat


class DailyStatSerializer(serializers.ModelSerializer):
    placement = serializers.SerializerMethodField()

    class Meta:
        model = DailyStat
        fields = ["date", "solved", "solved_cml", "placement"]

    def get_placement(self, obj):
        return obj.placements.get(self.context.get("chat_id"))
