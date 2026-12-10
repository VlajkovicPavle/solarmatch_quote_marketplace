from typing import Self

from django.core.exceptions import BadRequest
from django.http import QueryDict
from pydantic import BaseModel, ConfigDict, Field

from marketplace.projects.project_constraints import MIN_PROJECT_REVISION


class ProjectDeleteRequestDTO(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True, extra="forbid")

    expected_revision: int = Field(ge=MIN_PROJECT_REVISION)

    @classmethod
    def from_query(cls, query: QueryDict) -> Self:
        values = query.getlist("expected_revision")
        if len(query) != 1 or len(values) != 1:
            raise BadRequest()
        value = values[0]
        if not value.isascii() or not value.isdecimal():
            raise BadRequest()
        try:
            return cls(expected_revision=int(value))
        except ValueError:
            raise BadRequest() from None
