import json
import logging
from collections.abc import Callable
from functools import partial

from django.db import transaction
from django.db.models import Case, DecimalField, F, Func, QuerySet, When
from django.http import Http404
from django.shortcuts import get_object_or_404

from marketplace.projects.models.enums import ProjectStatus
from marketplace.projects.models.project import Project
from marketplace.quotes.dto.quote_list_response_dto import (
    QuoteComparisonItemDTO,
    QuoteListResponseDTO,
    comparison_item,
)
from marketplace.quotes.dto.quote_offer_terms_dto import QuoteOfferTermsDTO
from marketplace.quotes.dto.quote_submission_dto import QuoteSubmissionDTO
from marketplace.quotes.dto.quote_submission_response_dto import (
    QuoteSubmissionResponseDTO,
    from_quote,
)
from marketplace.quotes.exceptions.quote_edit_conflict import QuoteEditConflict
from marketplace.quotes.exceptions.quote_submission_conflict import (
    QuoteSubmissionConflict,
)
from marketplace.quotes.exceptions.quote_withdrawal_conflict import (
    QuoteWithdrawalConflict,
)
from marketplace.quotes.models.enums import QuoteStatus
from marketplace.quotes.models.quote import Quote
from marketplace.quotes.price_per_watt import CENTS_PER_DOLLAR, WATTS_PER_KILOWATT
from marketplace.quotes.quote_address_access import address_permitted_quotes
from marketplace.quotes.quote_filters import QuoteFilters, QuoteSort
from marketplace.quotes.validators.quote_submission_validator import (
    QuoteSubmissionValidator,
)
from utils.pagination import PagedFilter, PageRequest, read_page

logger = logging.getLogger("django.solarmatch.quotes")


def find_quotes(
    installer_id: int, query: PagedFilter[QuoteFilters]
) -> QuoteListResponseDTO[QuoteSubmissionResponseDTO]:
    quotes = Quote.objects.filter(installer_id=installer_id)
    criteria = query.criteria
    if criteria is not None and criteria.status is not None:
        quotes = quotes.filter(status=criteria.status)
    if criteria is not None and criteria.exclude_status is not None:
        quotes = quotes.exclude(status=criteria.exclude_status)
    if criteria is not None and criteria.project_id is not None:
        quotes = quotes.filter(project_id=criteria.project_id)
    return _quote_page(quotes.order_by("id"), query.page, from_quote)


def find_project_quotes(
    owner_id: int, project_id: int, query: PagedFilter[QuoteSort]
) -> QuoteListResponseDTO[QuoteComparisonItemDTO]:
    if not Project.objects.filter(pk=project_id, owner_id=owner_id).exists():
        raise Http404()
    quotes = Quote.objects.filter(
        project_id=project_id, project__owner_id=owner_id
    ).exclude(status=QuoteStatus.WITHDRAWN)
    match query.criteria:
        case QuoteSort.PRICE_PER_WATT:
            quotes = quotes.order_by(_price_per_watt_cents(), "id")
        case QuoteSort.WARRANTY_YEARS:
            quotes = quotes.order_by("-warranty_years", "id")
        case _:
            quotes = quotes.order_by("total_price", "id")
    return _quote_page(quotes, query.page, comparison_item)


def get_quote(installer_id: int, quote_id: int) -> QuoteSubmissionResponseDTO:
    quote = get_object_or_404(Quote, pk=quote_id, installer_id=installer_id)
    return from_quote(quote)


def get_quote_address(installer_id: int, quote_id: int) -> str:
    permitted_quotes = address_permitted_quotes(installer_id)
    return get_object_or_404(
        permitted_quotes.values_list("project__street_address", flat=True),
        pk=quote_id,
    )


@transaction.atomic
def edit_quote(
    installer_id: int, quote_id: int, dto: QuoteOfferTermsDTO
) -> QuoteSubmissionResponseDTO:
    QuoteSubmissionValidator.validate(dto)
    owned_quote = Quote.objects.filter(pk=quote_id, installer_id=installer_id)
    terms = dto.model_dump(include=set(QuoteOfferTermsDTO.model_fields))
    revision = Case(When(**terms, then=F("revision")), default=F("revision") + 1)
    updated = owned_quote.filter(status=QuoteStatus.PENDING).update(
        **terms, revision=revision
    )
    event = {"event": "quote_edit", "installer_id": installer_id, "quote_id": quote_id}
    if updated:
        quote = owned_quote.get()
        success = {**event, "outcome": "success"}
        transaction.on_commit(partial(logger.info, json.dumps(success)))
        return from_quote(quote)
    if not owned_quote.exists():
        raise Http404()
    reason = QuoteEditConflict.QUOTE_NOT_PENDING
    logger.info(json.dumps({**event, "outcome": "rejected", "reason": reason}))
    raise QuoteEditConflict(reason)


@transaction.atomic
def withdraw_quote(installer_id: int, quote_id: int) -> None:
    owned_quote = Quote.objects.filter(pk=quote_id, installer_id=installer_id)
    updated = owned_quote.filter(status=QuoteStatus.PENDING).update(
        status=QuoteStatus.WITHDRAWN
    )
    event = {
        "event": "quote_withdraw",
        "installer_id": installer_id,
        "quote_id": quote_id,
    }
    if updated:
        success = {**event, "outcome": "success"}
        transaction.on_commit(partial(logger.info, json.dumps(success)))
        return
    if not owned_quote.exists():
        raise Http404()
    reason = QuoteWithdrawalConflict.QUOTE_NOT_PENDING
    logger.info(json.dumps({**event, "outcome": "rejected", "reason": reason}))
    raise QuoteWithdrawalConflict(reason)


@transaction.atomic
def create_quote(
    installer_id: int, project_id: int, dto: QuoteSubmissionDTO
) -> QuoteSubmissionResponseDTO:
    QuoteSubmissionValidator.validate(dto)
    project = get_object_or_404(
        Project.objects.select_for_update().only("status", "revision"), pk=project_id
    )
    event = {
        "event": "quote_create",
        "installer_id": installer_id,
        "project_id": project_id,
    }
    reason = _conflict_reason(project, dto.expected_project_revision)
    if reason is not None:
        logger.info(json.dumps({**event, "outcome": "rejected", "reason": reason}))
        raise QuoteSubmissionConflict(reason)
    quote = Quote.objects.create(
        project=project,
        installer_id=installer_id,
        **dto.model_dump(include=set(QuoteOfferTermsDTO.model_fields)),
    )
    success = {**event, "outcome": "success", "quote_id": quote.pk}
    transaction.on_commit(partial(logger.info, json.dumps(success)))
    return from_quote(quote)


def _price_per_watt_cents() -> Func:
    watts = F("system_size_kw") * WATTS_PER_KILOWATT
    cents = F("total_price") * CENTS_PER_DOLLAR
    # DIV computes floor(cents / watts + 1/2) without intermediate rounding.
    return Func(
        2 * cents + watts, 2 * watts, function="DIV", output_field=DecimalField()
    )


def _quote_page[T: QuoteSubmissionResponseDTO](
    quotes: QuerySet[Quote], page: PageRequest, to_item: Callable[[Quote], T]
) -> QuoteListResponseDTO[T]:
    result = read_page(quotes, page)
    return {
        "items": tuple(to_item(quote) for quote in result.items),
        "page": result.page,
        "size": result.size,
        "next_page": result.next_page,
    }


def _conflict_reason(project: Project, expected_revision: int) -> str | None:
    if project.revision != expected_revision:
        return QuoteSubmissionConflict.STALE_REVISION
    if project.status != ProjectStatus.OPEN:
        return QuoteSubmissionConflict.PROJECT_CLOSED
    return None
