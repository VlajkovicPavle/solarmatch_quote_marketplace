from pydantic import Field

from infrastructure.dto.paged_list_request_dto import PagedListRequestDTO
from marketplace.locations.state_code import STATE_CODE_PATTERN
from marketplace.projects.project_filters import ProjectFilters


class ProjectListRequestDTO(PagedListRequestDTO[ProjectFilters.ByState]):
    state: str | None = Field(default=None, pattern=STATE_CODE_PATTERN)

    def _criterion(self) -> ProjectFilters.ByState | None:
        return ProjectFilters.ByState(self.state) if self.state is not None else None
