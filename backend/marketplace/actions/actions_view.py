from http import HTTPStatus

from django.core.exceptions import BadRequest
from django.http import HttpRequest, HttpResponse
from django.views.decorators.http import require_POST
from pydantic import ValidationError

from marketplace.actions.accept_quote import accept_quote as accept_project_quote
from marketplace.actions.dto.accept_quote_dto import AcceptQuoteDTO
from marketplace.actions.exceptions.quote_acceptance_conflict import (
    QuoteAcceptanceConflict,
)


@require_POST
def accept_quote(request: HttpRequest, project_id: int, quote_id: int) -> HttpResponse:
    if request.GET:
        raise BadRequest()
    try:
        dto = AcceptQuoteDTO.model_validate_json(request.body)
    except ValidationError:
        raise BadRequest() from None
    try:
        accept_project_quote(
            request.actor.profile_id,
            project_id,
            quote_id,
            dto.expected_quote_revision,
            request_id=getattr(request, "request_id", None),
        )
    except QuoteAcceptanceConflict:
        return HttpResponse(status=HTTPStatus.CONFLICT)
    return HttpResponse(status=HTTPStatus.NO_CONTENT)
