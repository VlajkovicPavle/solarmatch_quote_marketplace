from django.http import HttpRequest
from django.utils.deprecation import MiddlewareMixin

from users.access.actor_resolver import resolve_actor


class ActorMiddleware(MiddlewareMixin):
    def process_view(
        self, request: HttpRequest, view_func, view_args, view_kwargs
    ) -> None:
        request.actor = resolve_actor(request.user)
