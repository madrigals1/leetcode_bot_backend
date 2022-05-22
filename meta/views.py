from typing import Any, Dict

from rest_framework import viewsets

from meta.paginations import CustomPagination


class CustomModelViewSet(viewsets.ModelViewSet):
    pagination_class = CustomPagination
    serializer_classes: Dict[str, Any] = {}
    nested_routes: Dict[str, Any] = {}

    def _update_filter_with_value(self, filter, value) -> Dict[str, Any]:
        updated_filter = {}

        for filter_key, filter_value in filter.items():
            if isinstance(filter_value, list):
                for i in range(len(filter_value)):
                    if filter_value[i] == "kw":
                        filter_value[i] = value

                updated_filter[filter_key] = filter_value
            else:
                if filter_value == "kw":
                    updated_filter[filter_key] = value
                else:
                    updated_filter[filter_key] = filter_value

        return updated_filter

    def get_serializer_class(self):
        if not hasattr(self, "serializer_classes"):
            return self.serializer_class

        return self.serializer_classes.get(self.action, self.serializer_class)

    def get_queryset(self):
        if not hasattr(self, "nested_routes"):
            return self.queryset

        for kwarg, filter in self.nested_routes.items():
            if value := self.kwargs.get(kwarg):
                updated_filter = self._update_filter_with_value(filter, value)
                return self.queryset.filter(**updated_filter)

        return self.queryset
