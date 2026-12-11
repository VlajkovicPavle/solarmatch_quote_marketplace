import json
import logging
from collections.abc import Callable
from functools import partial

from django.core.exceptions import BadRequest
from django.db import transaction
from django.shortcuts import get_object_or_404

from marketplace.projects.dto.installer_project_detail_dto import (
    InstallerProjectDetailDTO,
)
from marketplace.projects.dto.project_detail_response_dto import (
    ProjectDetailResponseDTO,
)
from marketplace.projects.dto.project_edit_dto import ProjectEditDTO
from marketplace.projects.dto.project_list_response_dto import (
    HomeownerProjectDTO,
    HomeownerProjectPageDTO,
    InstallerProjectPageDTO,
    ProjectListResponseDTO,
    ProjectPageFields,
    homeowner_project,
    installer_project,
)
from marketplace.projects.dto.project_submission_dto import ProjectSubmissionDTO
from marketplace.projects.exceptions.project_write_conflict import ProjectWriteConflict
from marketplace.projects.models.enums import ProjectStatus, RoofType
from marketplace.projects.models.project import Project
from marketplace.projects.project_filters import ProjectFilters
from marketplace.projects.validators.project_submission_validator import (
    ProjectSubmissionValidator,
)
from marketplace.quotes.quote_address_access import address_permitted_quotes
from users.access.actor import Actor, Role
from utils.clock import Clock
from utils.pagination import Page, PagedFilter, read_page

logger = logging.getLogger("django.solarmatch.projects")

_EDIT_EVENT = "project_edit"
_DELETE_EVENT = "project_delete"

_COMMON_FIELDS = (
    "id",
    "revision",
    "state",
    "zip_code",
    "roof_type",
    "average_monthly_electric_bill",
)


def get_roof_types() -> list[dict[str, str]]:
    return [{"value": value, "label": label} for value, label in RoofType.choices]


def get_project(actor: Actor, project_id: int) -> ProjectDetailResponseDTO:
    match actor.role:
        case Role.HOMEOWNER:
            project = get_object_or_404(
                Project, pk=project_id, owner_id=actor.profile_id
            )
            return {**homeowner_project(project), "type": Role.HOMEOWNER}
        case Role.INSTALLER:
            detail = get_installer_project(actor.profile_id, project_id)
            return {**detail, "type": Role.INSTALLER}
        case _:
            raise TypeError("Unsupported actor role.")


def get_installer_project(
    installer_id: int, project_id: int
) -> InstallerProjectDetailDTO:
    projects = Project.objects.filter(pk=project_id)
    open_project = (
        projects.filter(status=ProjectStatus.OPEN)
        .only(*_COMMON_FIELDS, "status")
        .first()
    )
    if open_project is not None:
        return {**installer_project(open_project), "status": open_project.status}

    permitted_quotes = address_permitted_quotes(installer_id)
    project = get_object_or_404(
        projects.only(*_COMMON_FIELDS, "status", "street_address"),
        pk__in=permitted_quotes.values("project_id"),
    )
    return {
        **installer_project(project),
        "status": project.status,
        "street_address": project.street_address,
    }


def find_projects(
    actor: Actor, query: PagedFilter[ProjectFilters.ByState]
) -> ProjectListResponseDTO:
    match actor.role:
        case Role.HOMEOWNER:
            return _homeowner_projects(actor.profile_id, query)
        case Role.INSTALLER:
            return _installer_projects(query)
        case _:
            raise TypeError("Unsupported actor role.")


@transaction.atomic
def create_project(owner_id: int, dto: ProjectSubmissionDTO) -> HomeownerProjectDTO:
    ProjectSubmissionValidator.validate(dto)
    project = Project.objects.create(owner_id=owner_id, **_submission_fields(dto))
    _log_success_on_commit("project_create", owner_id, project.pk)
    return homeowner_project(project)


@transaction.atomic
def edit_project(
    owner_id: int, project_id: int, dto: ProjectEditDTO
) -> HomeownerProjectDTO:
    project = _locked_writable_project(
        owner_id, project_id, dto.expected_revision, _EDIT_EVENT
    )
    ProjectSubmissionValidator.validate(dto)
    changes = {
        field: value
        for field, value in _submission_fields(dto).items()
        if getattr(project, field) != value
    }
    if changes:
        for field, value in changes.items():
            setattr(project, field, value)
        project.revision += 1
        project.updated_at = Clock.now()
        project.save(update_fields=(*changes, "revision", "updated_at"))
    _log_success_on_commit(_EDIT_EVENT, owner_id, project_id)
    return homeowner_project(project)


@transaction.atomic
def delete_project(owner_id: int, project_id: int, expected_revision: int) -> None:
    project = _locked_writable_project(
        owner_id, project_id, expected_revision, _DELETE_EVENT
    )
    project.delete()
    _log_success_on_commit(_DELETE_EVENT, owner_id, project_id)


def _homeowner_projects(
    owner_id: int, query: PagedFilter[ProjectFilters.ByState]
) -> HomeownerProjectPageDTO:
    if query.criteria is not None:
        raise BadRequest()
    projects = Project.objects.filter(owner_id=owner_id).only(
        *_COMMON_FIELDS, "street_address", "note", "status"
    )
    page = read_page(projects.order_by("id"), query.page)
    return {**_project_page_fields(page, homeowner_project), "type": Role.HOMEOWNER}


def _installer_projects(
    query: PagedFilter[ProjectFilters.ByState],
) -> InstallerProjectPageDTO:
    projects = Project.objects.filter(status=ProjectStatus.OPEN).only(*_COMMON_FIELDS)
    if query.criteria is not None:
        projects = projects.filter(state_id=query.criteria.state)
    page = read_page(projects.order_by("id"), query.page)
    return {**_project_page_fields(page, installer_project), "type": Role.INSTALLER}


def _project_page_fields[T](
    page: Page[Project], to_item: Callable[[Project], T]
) -> ProjectPageFields[T]:
    return {
        "items": tuple(to_item(project) for project in page.items),
        "page": page.page,
        "size": page.size,
        "next_page": page.next_page,
    }


def _submission_fields(dto: ProjectSubmissionDTO) -> dict:
    return {
        "street_address": dto.street_address,
        "zip_code": dto.zip_code,
        "state_id": dto.state,
        "average_monthly_electric_bill": dto.average_monthly_electric_bill,
        "roof_type": dto.roof_type,
        "note": dto.note,
    }


def _log_success_on_commit(event: str, owner_id: int, project_id: int) -> None:
    record = {
        "event": event,
        "outcome": "success",
        "owner_id": owner_id,
        "project_id": project_id,
    }
    transaction.on_commit(partial(logger.info, json.dumps(record)))


def _write_conflict_reason(project: Project, expected_revision: int) -> str | None:
    if project.revision != expected_revision:
        return ProjectWriteConflict.STALE_REVISION
    if project.status == ProjectStatus.CLOSED:
        return ProjectWriteConflict.PROJECT_CLOSED
    if project.quote_set.exists():
        return ProjectWriteConflict.PROJECT_HAS_QUOTES
    return None


def _locked_writable_project(
    owner_id: int, project_id: int, expected_revision: int, event: str
) -> Project:
    project = get_object_or_404(
        Project.objects.select_for_update(), owner_id=owner_id, pk=project_id
    )
    reason = _write_conflict_reason(project, expected_revision)
    if reason is None:
        return project
    logger.info(
        json.dumps(
            {
                "event": event,
                "outcome": "rejected",
                "reason": reason,
                "owner_id": owner_id,
                "project_id": project_id,
            }
        )
    )
    raise ProjectWriteConflict(reason)
