from functools import partial

import pytest
from django.db import transaction
from django.http import Http404

from marketplace.models import Project
from marketplace.projects.dto.project_edit_dto import ProjectEditDTO
from marketplace.projects.exceptions.project_write_conflict import ProjectWriteConflict
from marketplace.projects.projects_service import delete_project, edit_project
from test_infrastructure.postgres_concurrency import assert_write_is_blocked
from users.models import HomeownerUser

# An app-scoped flush cascades to the account table that references the profiles.
pytestmark = pytest.mark.django_db(
    transaction=True, available_apps=["users", "marketplace"]
)


@pytest.fixture
def project(create_project):
    return create_project(HomeownerUser.objects.create())


def edit_request(project, street_address, note):
    return ProjectEditDTO(
        expected_revision=project.revision,
        state=project.state_id,
        zip_code=project.zip_code,
        roof_type=project.roof_type,
        average_monthly_electric_bill=str(project.average_monthly_electric_bill),
        street_address=street_address,
        note=note,
    )


def assert_retained_edit(project, request):
    project.refresh_from_db()
    assert project.revision == 2
    assert project.street_address == request.street_address
    assert project.note == request.note


def test_same_revision_edits_keep_first_edit(project):
    # Arrange
    winner = edit_request(project, "21 First Street", "Use the front door.")
    loser = edit_request(project, "37 Second Street", "Use the side door.")
    second_edit = partial(edit_project, project.owner_id, project.pk, loser)

    # Act and Assert
    with transaction.atomic():
        saved = edit_project(project.owner_id, project.pk, winner)
        assert_write_is_blocked(second_edit)
    with pytest.raises(ProjectWriteConflict) as conflict:
        second_edit()

    # Assert
    assert saved["revision"] == 2
    assert conflict.value.reason == ProjectWriteConflict.STALE_REVISION
    assert_retained_edit(project, winner)


def test_edit_before_delete_rejects_stale_delete(project):
    # Arrange
    winner = edit_request(project, "21 First Street", "Use the front door.")

    # Act and Assert
    saved = edit_project(project.owner_id, project.pk, winner)
    with pytest.raises(ProjectWriteConflict) as conflict:
        delete_project(project.owner_id, project.pk, project.revision)

    # Assert
    assert saved["revision"] == 2
    assert conflict.value.reason == ProjectWriteConflict.STALE_REVISION
    assert_retained_edit(project, winner)


def test_delete_before_edit_reports_project_not_found(project):
    # Arrange
    request = edit_request(project, "21 First Street", "Use the front door.")

    # Act and Assert
    delete_project(project.owner_id, project.pk, project.revision)
    with pytest.raises(Http404):
        edit_project(project.owner_id, project.pk, request)

    # Assert
    assert not Project.objects.filter(pk=project.pk).exists()
