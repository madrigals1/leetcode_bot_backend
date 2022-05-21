from rest_framework import viewsets


class CustomModelViewSet(viewsets.ModelViewSet):
    def get_serializer_class(self):
        if not hasattr(self, "serializer_classes"):
            return self.serializer_class

        return self.serializer_classes.get(self.action, self.serializer_class)
