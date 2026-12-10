from decimal import Decimal
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)

from marketplace.locations.state_code import STATE_CODE_PATTERN
from marketplace.projects.models.enums import RoofType
from marketplace.projects.project_constraints import ZIP_CODE_PATTERN


class ProjectSubmissionDTO(BaseModel):
    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", hide_input_in_errors=True
    )

    street_address: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1)
    ]
    zip_code: str = Field(pattern=ZIP_CODE_PATTERN)
    state: str = Field(pattern=STATE_CODE_PATTERN)
    average_monthly_electric_bill: Decimal = Field(strict=False, allow_inf_nan=True)
    roof_type: RoofType
    note: str = ""

    @field_validator(
        "average_monthly_electric_bill", mode="before", json_schema_input_type=str
    )
    @classmethod
    def require_bill_string(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Use a string for the monthly bill.")
        return value

    @field_validator("roof_type", mode="before")
    @classmethod
    def parse_roof_type(cls, value: object) -> RoofType:
        return RoofType(value)

    @field_validator("note", mode="before", json_schema_input_type=str | None)
    @classmethod
    def default_null_note(cls, value: object) -> object:
        return "" if value is None else value
