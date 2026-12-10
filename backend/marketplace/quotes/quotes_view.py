from http import HTTPStatus

from django.core.exceptions import BadRequest
from django.core.exceptions import ValidationError as BusinessValidationError
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST
from pydantic import ValidationError

from marketplace.quotes import quotes_service
from marketplace.quotes.dto.project_quote_list_request_dto import (
    ProjectQuoteListRequestDTO,
)
from marketplace.quotes.dto.quote_list_request_dto import QuoteListRequestDTO
from marketplace.quotes.dto.quote_offer_terms_dto import QuoteOfferTermsDTO
from marketplace.quotes.dto.quote_submission_dto import QuoteSubmissionDTO
from marketplace.quotes.exceptions.quote_edit_conflict import QuoteEditConflict
from marketplace.quotes.exceptions.quote_submission_conflict import (
    QuoteSubmissionConflict,
)
from marketplace.quotes.exceptions.quote_withdrawal_conflict import (
    QuoteWithdrawalConflict,
)


@require_GET
@never_cache
def list_quotes(request: HttpRequest) -> JsonResponse:
    query = QuoteListRequestDTO.from_query(request.GET).to_filter()
    return JsonResponse(quotes_service.find_quotes(request.actor.profile_id, query))


@require_GET
@never_cache
def list_project_quotes(request: HttpRequest, project_id: int) -> JsonResponse:
    query = ProjectQuoteListRequestDTO.from_query(request.GET).to_filter()
    return JsonResponse(
        quotes_service.find_project_quotes(request.actor.profile_id, project_id, query)
    )


@require_GET
@never_cache
def get_quote(request: HttpRequest, quote_id: int) -> JsonResponse:
    if request.GET:
        raise BadRequest()
    return JsonResponse(quotes_service.get_quote(request.actor.profile_id, quote_id))


@require_GET
@never_cache
def get_quote_address(request: HttpRequest, quote_id: int) -> JsonResponse:
    if request.GET:
        raise BadRequest()
    address = quotes_service.get_quote_address(request.actor.profile_id, quote_id)
    return JsonResponse({"street_address": address})


@require_http_methods(["DELETE"])
def withdraw_quote(request: HttpRequest, quote_id: int) -> HttpResponse:
    if request.GET or request.body:
        raise BadRequest()
    try:
        quotes_service.withdraw_quote(request.actor.profile_id, quote_id)
    except QuoteWithdrawalConflict:
        return HttpResponse(status=HTTPStatus.CONFLICT)
    return HttpResponse(status=HTTPStatus.NO_CONTENT)


@require_http_methods(["PUT"])
def edit_quote(request: HttpRequest, quote_id: int) -> HttpResponse:
    if request.GET:
        raise BadRequest()
    dto = _parse_terms(request, QuoteOfferTermsDTO)
    try:
        quote = quotes_service.edit_quote(request.actor.profile_id, quote_id, dto)
    except BusinessValidationError:
        raise BadRequest() from None
    except QuoteEditConflict:
        return HttpResponse(status=HTTPStatus.CONFLICT)
    return JsonResponse(quote)


@require_POST
def create_quote(request: HttpRequest, project_id: int) -> HttpResponse:
    dto = _parse_terms(request, QuoteSubmissionDTO)
    try:
        quote = quotes_service.create_quote(request.actor.profile_id, project_id, dto)
    except BusinessValidationError:
        raise BadRequest() from None
    except QuoteSubmissionConflict:
        return HttpResponse(status=HTTPStatus.CONFLICT)
    return JsonResponse(quote, status=HTTPStatus.CREATED)


def _parse_terms[T: QuoteOfferTermsDTO](request: HttpRequest, dto: type[T]) -> T:
    try:
        return dto.model_validate_json(request.body)
    except ValidationError:
        raise BadRequest() from None
