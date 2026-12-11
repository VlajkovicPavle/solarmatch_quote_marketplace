from http import HTTPStatus

from django.core.exceptions import BadRequest
from django.core.exceptions import ValidationError as BusinessValidationError
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST
from pydantic import ValidationError

from marketplace.projects import projects_service
from marketplace.projects.dto.project_delete_request_dto import ProjectDeleteRequestDTO
from marketplace.projects.dto.project_edit_dto import ProjectEditDTO
from marketplace.projects.dto.project_list_request_dto import ProjectListRequestDTO
from marketplace.projects.dto.project_submission_dto import ProjectSubmissionDTO
from marketplace.projects.exceptions.project_write_conflict import ProjectWriteConflict
from marketplace.projects.projects_service import find_projects, get_roof_types


@require_GET
def list_roof_types(request: HttpRequest) -> JsonResponse:
    return JsonResponse({"roof_types": get_roof_types()})


@require_GET
@never_cache
def list_projects(request: HttpRequest) -> JsonResponse:
    query = ProjectListRequestDTO.from_query(request.GET).to_filter()
    return JsonResponse(find_projects(request.actor, query))


@require_GET
@never_cache
def get_project(request: HttpRequest, project_id: int) -> JsonResponse:
    if request.GET:
        raise BadRequest()
    return JsonResponse(projects_service.get_project(request.actor, project_id))


def _parse_submission[T: ProjectSubmissionDTO](request: HttpRequest, dto: type[T]) -> T:
    try:
        return dto.model_validate_json(request.body)
    except ValidationError:
        raise BadRequest() from None


@require_POST
def create_project(request: HttpRequest) -> JsonResponse:
    dto = _parse_submission(request, ProjectSubmissionDTO)
    try:
        project = projects_service.create_project(request.actor.profile_id, dto)
    except BusinessValidationError:
        raise BadRequest() from None
    return JsonResponse(project, status=HTTPStatus.CREATED)


@require_http_methods(["PUT"])
def edit_project(request: HttpRequest, project_id: int) -> HttpResponse:
    dto = _parse_submission(request, ProjectEditDTO)
    try:
        project = projects_service.edit_project(
            request.actor.profile_id, project_id, dto
        )
    except BusinessValidationError:
        raise BadRequest() from None
    except ProjectWriteConflict:
        return HttpResponse(status=HTTPStatus.CONFLICT)
    return JsonResponse(project)


@require_http_methods(["DELETE"])
def delete_project(request: HttpRequest, project_id: int) -> HttpResponse:
    if request.body:
        raise BadRequest()
    dto = ProjectDeleteRequestDTO.from_query(request.GET)
    try:
        projects_service.delete_project(
            request.actor.profile_id, project_id, dto.expected_revision
        )
    except ProjectWriteConflict:
        return HttpResponse(status=HTTPStatus.CONFLICT)
    return HttpResponse(status=HTTPStatus.NO_CONTENT)
