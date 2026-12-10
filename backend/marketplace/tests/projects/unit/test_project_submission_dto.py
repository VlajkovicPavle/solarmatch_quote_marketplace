import json
from decimal import Decimal

import pytest
from pydantic import ValidationError

from marketplace.projects.dto.project_submission_dto import ProjectSubmissionDTO


def test_preserves_zip_and_exact_bill(submission_fields):
    # Arrange
    bill = "125.12345678901234567890123456789"
    body = json.dumps({**submission_fields, "average_monthly_electric_bill": bill})

    # Act
    dto = ProjectSubmissionDTO.model_validate_json(body)

    # Assert
    assert dto.zip_code == "02108"
    assert dto.average_monthly_electric_bill == Decimal(bill)


def test_rejects_json_number_for_bill(submission_fields):
    # Arrange
    body = json.dumps({**submission_fields, "average_monthly_electric_bill": 125.50})

    # Act and Assert
    with pytest.raises(ValidationError) as error:
        ProjectSubmissionDTO.model_validate_json(body)
    assert ("average_monthly_electric_bill",) in {
        issue["loc"] for issue in error.value.errors()
    }
