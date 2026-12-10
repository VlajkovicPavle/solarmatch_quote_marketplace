import pytest
from django.core.exceptions import ValidationError

from marketplace.projects.dto.project_submission_dto import ProjectSubmissionDTO
from marketplace.projects.validators import project_submission_validator
from marketplace.projects.validators.project_submission_validator import (
    ProjectSubmissionValidator,
)


@pytest.fixture
def supported_state(monkeypatch):
    monkeypatch.setattr(
        project_submission_validator,
        "state_exists",
        lambda criteria: criteria.code == "MA",
    )


def test_accepts_whole_cents_and_maximum_note(submission_fields, supported_state):
    # Arrange
    dto = ProjectSubmissionDTO.model_validate({**submission_fields, "note": "a" * 1000})

    # Act
    result = ProjectSubmissionValidator.validate(dto)

    # Assert
    assert result is None


@pytest.mark.parametrize(
    ("field", "value", "code"),
    [
        ("average_monthly_electric_bill", "125.501", "fractional_cent"),
        ("note", "a" * 1001, "max_length"),
        ("state", "ZZ", "unsupported_state"),
    ],
    ids=["fractional-cent", "long-note", "unknown-state"],
)
def test_reports_field_error(submission_fields, supported_state, field, value, code):
    # Arrange
    dto = ProjectSubmissionDTO.model_validate({**submission_fields, field: value})

    # Act and Assert
    with pytest.raises(ValidationError) as error:
        ProjectSubmissionValidator.validate(dto)
    assert code in {issue.code for issue in error.value.error_dict[field]}
