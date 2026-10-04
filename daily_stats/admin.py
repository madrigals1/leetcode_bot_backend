from django.contrib import admin

from daily_stats.models import DailyStat


class DailyStatAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "date", "solved", "solved_cml"]
    list_filter = ["date"]
    search_fields = ["user__username"]


admin.site.register(DailyStat, DailyStatAdmin)
