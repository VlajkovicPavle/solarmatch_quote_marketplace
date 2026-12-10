from http import HTTPStatus

from django.contrib.auth.middleware import LoginRequiredMiddleware
from django.http import HttpResponse


class SessionLoginRequiredMiddleware(LoginRequiredMiddleware):
    def handle_no_permission(self, request, view_func) -> HttpResponse:
        return HttpResponse(status=HTTPStatus.UNAUTHORIZED)
