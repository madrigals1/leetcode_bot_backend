from django.contrib import admin

from channel.models import Channel, ChannelUser


class ChannelAdmin(admin.ModelAdmin):
    list_display = ["id", "chat_id", "provider", "user_limit"]


class ChannelUserAdmin(admin.ModelAdmin):
    list_display = ["id", "channel", "user"]


admin.site.register(Channel, ChannelAdmin)
admin.site.register(ChannelUser, ChannelUserAdmin)
