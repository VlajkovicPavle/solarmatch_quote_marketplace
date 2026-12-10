from dataclasses import dataclass, replace
from functools import wraps
from typing import Self

from django.contrib.auth.decorators import login_not_required
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest
from django.urls import URLPattern, path

from users.access.actor import Role


def _route_callback(view, role: Role | None = None):
    @wraps(view)
    def callback(request: HttpRequest, *args, **kwargs):
        if role is not None:
            actor = getattr(request, "actor", None)
            if actor is None or actor.role != role:
                raise PermissionDenied
        return view(request, *args, **kwargs)

    callback.login_required = True
    return callback


@dataclass(frozen=True, slots=True)
class _RouteGroup:
    is_public: bool = False
    role: Role | None = None
    version: str | None = None

    def versioned(self, version: str) -> Self:
        if (
            not isinstance(version, str)
            or not version.isascii()
            or not version.isdigit()
        ):
            raise ValueError("The API version must be a string of ASCII digits.")
        return replace(self, version=version)

    def path(self, route: str, view, *, name: str) -> URLPattern:
        segments = []
        callback = _route_callback(view, self.role)
        if self.is_public:
            segments.append("public")
            callback = login_not_required(callback)
        elif self.role is not None:
            segments.append(self.role.value)
        if self.version is not None:
            segments.append(f"v{self.version}")
        segments.append(route)
        return path("/".join(segments), callback, name=name)


class ApiRoutes:
    @staticmethod
    def public() -> _RouteGroup:
        return _RouteGroup(is_public=True)

    @staticmethod
    def authenticated() -> _RouteGroup:
        return _RouteGroup()

    @staticmethod
    def for_role(role: Role) -> _RouteGroup:
        if not isinstance(role, Role):
            raise TypeError("A role route requires a Role.")
        return _RouteGroup(role=role)
