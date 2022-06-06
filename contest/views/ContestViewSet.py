from contest.models import Contest
from contest.serializers import ContestSerializer
from meta.views import CustomModelViewSet


class ContestViewSet(CustomModelViewSet):
    queryset = Contest.objects.all()
    serializer_class = ContestSerializer
