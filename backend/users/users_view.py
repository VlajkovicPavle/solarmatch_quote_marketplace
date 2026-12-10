from http import HTTPStatus

from django.contrib.auth.decorators import login_not_required
from django.core.exceptions import BadRequest
from django.db import IntegrityError
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST
from psycopg.errors import UniqueViolation
from pydantic import ValidationError

from users.dto.create_account_dto import create_account_adapter
from users.dto.login_dto import LoginDTO
from users.dto.user_summary_dto import from_user
from users.session.session_service import end_session, start_session
from users.users_service import create_account, verify_credentials


@login_not_required
@require_GET
@never_cache
@ensure_csrf_cookie
def csrf(request: HttpRequest) -> HttpResponse:
    return HttpResponse(status=HTTPStatus.NO_CONTENT)


@login_not_required
@require_POST
def register(request: HttpRequest) -> HttpResponse:
    try:
        dto = create_account_adapter.validate_json(request.body)
    except ValidationError:
        raise BadRequest() from None

    try:
        create_account(dto)
    except IntegrityError as exc:
        cause = exc.__cause__
        if not isinstance(cause, UniqueViolation):
            raise
        if cause.diag.constraint_name != "users_email_ci_unique":
            raise
        return HttpResponse(status=HTTPStatus.CONFLICT)
    return HttpResponse(status=HTTPStatus.CREATED)


@login_not_required
@require_POST
def login(request: HttpRequest) -> HttpResponse:
    try:
        dto = LoginDTO.model_validate_json(request.body)
    except ValidationError:
        raise BadRequest() from None

    user = verify_credentials(dto)
    if user is None:
        return HttpResponse(status=HTTPStatus.UNAUTHORIZED)
    start_session(request, user)
    return HttpResponse(status=HTTPStatus.NO_CONTENT)


@require_POST
def logout(request: HttpRequest) -> HttpResponse:
    end_session(request)
    return HttpResponse(status=HTTPStatus.NO_CONTENT)


@require_GET
@never_cache
def me(request: HttpRequest) -> JsonResponse:
    return JsonResponse(from_user(request.user))
