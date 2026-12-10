from django.core.exceptions import ValidationError

from marketplace.locations.locations_service import state_exists
from marketplace.locations.state_filters import StateFilters
from marketplace.projects.dto.project_submission_dto import ProjectSubmissionDTO
from marketplace.projects.project_constraints import MAX_NOTE_LENGTH

_CENTS_EXPONENT = -2
_BILL_FIELD = "average_monthly_electric_bill"


def _field_error(field: str, message: str, code: str) -> ValidationError:
    return ValidationError({field: ValidationError(message, code=code)})


class ProjectSubmissionValidator:
    @staticmethod
    def validate(dto: ProjectSubmissionDTO) -> None:
        bill = dto.average_monthly_electric_bill
        if not bill.is_finite() or bill < 0:
            raise _field_error(
                _BILL_FIELD, "Use a finite nonnegative bill.", "invalid_amount"
            )

        _, digits, exponent = bill.as_tuple()
        if exponent < _CENTS_EXPONENT and any(digits[exponent - _CENTS_EXPONENT :]):
            raise _field_error(_BILL_FIELD, "Use whole cents.", "fractional_cent")
        if len(dto.note) > MAX_NOTE_LENGTH:
            raise _field_error(
                "note", f"The note exceeds {MAX_NOTE_LENGTH} characters.", "max_length"
            )
        if not state_exists(StateFilters.ByCode(dto.state)):
            raise _field_error("state", "Unsupported state.", "unsupported_state")
