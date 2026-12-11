from typing import NotRequired

from marketplace.projects.dto.project_list_response_dto import InstallerProjectDTO


class InstallerProjectDetailDTO(InstallerProjectDTO):
    status: str
    street_address: NotRequired[str]
