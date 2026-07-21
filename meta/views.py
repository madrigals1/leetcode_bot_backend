from typing import Any, Dict

from rest_framework import viewsets

from meta.paginations import CustomPagination


class CustomModelViewSet(viewsets.ModelViewSet):
    pagination_class = CustomPagination
    serializer_classes: Dict[str, Any] = {}
    nested_fields: Dict[str, str] = {}

    def get_serializer_class(self):
        if not hasattr(self, "serializer_classes"):
            return self.serializer_class

        return self.serializer_classes.get(self.action, self.serializer_class)

    def get_queryset(self):
        queryset = super().get_queryset()
        for url_kwarg, model_field in self.nested_fields.items():
            pk = self.kwargs.get(url_kwarg)
            if pk:
                queryset = queryset.filter(**{model_field: pk})
        return queryset

    def create(self, request, *args, **kwargs):
        for url_kwarg, model_field in self.nested_fields.items():
            pk = self.kwargs.get(url_kwarg)
            if pk:
                field_name = model_field.replace("_id", "")
                request.data[field_name] = pk
        return super().create(request, *args, **kwargs)
