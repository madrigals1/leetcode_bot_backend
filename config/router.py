from rest_framework_nested import routers

from channel import views as channel_views
from subscription import views as subscription_views
from user import views as user_views

router = routers.DefaultRouter()


# --------------------------------------------------------------------------------------
# user
# --------------------------------------------------------------------------------------

router.register(r"users", user_views.UserViewSet, basename="user")

# --------------------------------------------------------------------------------------
# subscription
# --------------------------------------------------------------------------------------

router.register(
    r"subscriptions", subscription_views.SubscriptionViewSet, basename="subscription"
)

# --------------------------------------------------------------------------------------
# channel
# --------------------------------------------------------------------------------------

router.register(r"channels", channel_views.ChannelViewSet, basename="channel")
router.register(
    r"channel-users", channel_views.ChannelUserViewSet, basename="channeluser"
)

channel_router = routers.NestedDefaultRouter(router, r"channels", lookup="channel")
channel_router.register(
    r"channel-users",
    channel_views.ChannelUserViewSet,
    basename="channelchanneluser",
)
