from meta.views import CustomModelViewSet
from subscription.models import Subscription
from subscription.serializers import SubscriptionSerializer


class SubscriptionViewSet(CustomModelViewSet):
    # /api/v1/subscriptions/
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
