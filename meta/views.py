from typing import Any, Dict

from rest_framework import viewsets

from meta.paginations import CustomPagination


class CustomModelViewSet(viewsets.ModelViewSet):
    pagination_class = CustomPagination
    serializer_classes: Dict[str, Any] = {}

    def get_serializer_class(self):
        if not hasattr(self, "serializer_classes"):
            return self.serializer_class

        return self.serializer_classes.get(self.action, self.serializer_class)
