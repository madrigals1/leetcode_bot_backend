from typing import Any

from django.conf import settings
from django.forms.utils import pretty_name
from django.http import HttpResponseRedirect
from rest_framework.decorators import action


def NestedRedirectAction(*url_paths: str) -> Any:
    class Mixin:
        pass

    if not settings.DEBUG:
        return Mixin

    for url_path in url_paths:

        def placeholder(self, request, pk=None):
            url = request.build_absolute_uri()
            correct_url = url[:-7] + "/"
            return HttpResponseRedirect(redirect_to=correct_url)

        decorator = action(
            detail=True,
            url_path=f"{url_path}_redir",
            methods=["get"],
            name=pretty_name(url_path),
        )

        placeholder.__name__ = url_path
        setattr(Mixin, url_path, decorator(placeholder))

    return Mixin
