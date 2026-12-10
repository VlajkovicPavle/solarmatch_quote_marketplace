from pydantic import Field, field_validator

from infrastructure.dto.paged_list_request_dto import PagedListRequestDTO
from marketplace.quotes.models.enums import QuoteStatus
from marketplace.quotes.quote_filters import QuoteFilters


class QuoteListRequestDTO(PagedListRequestDTO[QuoteFilters]):
    status: QuoteStatus | None = Field(default=None, strict=False)
    exclude_status: QuoteStatus | None = Field(default=None, strict=False)
    project_id: int | None = Field(default=None, gt=0)

    @field_validator("project_id", mode="before")
    @classmethod
    def parse_project_id(cls, value: str) -> int:
        if not isinstance(value, str) or not value.isascii() or not value.isdecimal():
            raise ValueError("Expected ASCII digits.")
        return int(value)

    def _criterion(self) -> QuoteFilters:
        return QuoteFilters(
            status=self.status,
            project_id=self.project_id,
            exclude_status=self.exclude_status,
        )
