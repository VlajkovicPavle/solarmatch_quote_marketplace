from pydantic import Field

from infrastructure.dto.paged_list_request_dto import PagedListRequestDTO
from marketplace.locations.state_code import STATE_CODE_PATTERN
from marketplace.locations.state_filters import StateFilters


class StateListRequestDTO(PagedListRequestDTO[StateFilters.ByCode]):
    code: str | None = Field(default=None, pattern=STATE_CODE_PATTERN)

    def _criterion(self) -> StateFilters.ByCode | None:
        return StateFilters.ByCode(self.code) if self.code is not None else None
