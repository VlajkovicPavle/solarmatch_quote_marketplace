import json
import logging
from functools import partial

from django.db import transaction
from django.shortcuts import get_object_or_404

from marketplace.actions.exceptions.quote_acceptance_conflict import (
    QuoteAcceptanceConflict,
)
from marketplace.projects.models.enums import ProjectStatus
from marketplace.projects.models.project import Project
from marketplace.quotes.models.enums import QuoteStatus
from marketplace.quotes.models.quote import Quote
from utils.clock import Clock

logger = logging.getLogger("django.solarmatch.actions")


@transaction.atomic
def accept_quote(
    owner_id: int,
    project_id: int,
    quote_id: int,
    expected_quote_revision: int,
    *,
    request_id: str | None = None,
) -> None:
    event = {
        "event": "quote_accept",
        "owner_id": owner_id,
        "project_id": project_id,
        "quote_id": quote_id,
    }
    if request_id is not None:
        event["request_id"] = request_id

    # WARNING: Lock the project first to serialize acceptance with quote submission.
    project = get_object_or_404(
        Project.objects.select_for_update().only("status"),
        pk=project_id,
        owner_id=owner_id,
    )
    if project.status != ProjectStatus.OPEN:
        raise _conflict(event, QuoteAcceptanceConflict.PROJECT_CLOSED)

    project_quotes = Quote.objects.filter(project_id=project_id)
    selected = get_object_or_404(
        project_quotes.select_for_update().only("status", "revision"), pk=quote_id
    )
    if selected.status != QuoteStatus.PENDING:
        raise _conflict(event, QuoteAcceptanceConflict.QUOTE_NOT_PENDING)
    # NOTE: Only the selected offer's terms must match the homeowner's comparison.
    if selected.revision != expected_quote_revision:
        raise _conflict(event, QuoteAcceptanceConflict.STALE_REVISION)

    selected.status = QuoteStatus.ACCEPTED
    selected.save(update_fields=["status"])
    project_quotes.filter(status=QuoteStatus.PENDING).update(
        status=QuoteStatus.DECLINED
    )
    project.status = ProjectStatus.CLOSED
    project.updated_at = Clock.now()
    project.save(update_fields=["status", "updated_at"])
    success = {**event, "outcome": "success"}
    transaction.on_commit(partial(logger.info, json.dumps(success)))


def _conflict(event: dict, reason: str) -> QuoteAcceptanceConflict:
    logger.info(json.dumps({**event, "outcome": "rejected", "reason": reason}))
    return QuoteAcceptanceConflict(reason)
