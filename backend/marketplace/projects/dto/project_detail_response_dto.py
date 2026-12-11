from typing import Literal

from marketplace.projects.dto.installer_project_detail_dto import (
    InstallerProjectDetailDTO,
)
from marketplace.projects.dto.project_list_response_dto import HomeownerProjectDTO
from users.access.actor import Role


class HomeownerProjectDetailResponseDTO(HomeownerProjectDTO):
    type: Literal[Role.HOMEOWNER]


class InstallerProjectDetailResponseDTO(InstallerProjectDetailDTO):
    type: Literal[Role.INSTALLER]


type ProjectDetailResponseDTO = (
    HomeownerProjectDetailResponseDTO | InstallerProjectDetailResponseDTO
)
