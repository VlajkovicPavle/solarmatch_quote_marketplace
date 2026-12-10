from typing import Literal, TypedDict

from marketplace.projects.models.project import Project
from users.access.actor import Role


class InstallerProjectDTO(TypedDict):
    id: int
    revision: int
    state: str
    zip_code: str
    roof_type: str
    average_monthly_electric_bill: str


class HomeownerProjectDTO(InstallerProjectDTO):
    street_address: str
    note: str
    status: str


class ProjectPageFields[T](TypedDict):
    items: tuple[T, ...]
    page: int
    size: int
    next_page: int | None


class HomeownerProjectPageDTO(ProjectPageFields[HomeownerProjectDTO]):
    type: Literal[Role.HOMEOWNER]


class InstallerProjectPageDTO(ProjectPageFields[InstallerProjectDTO]):
    type: Literal[Role.INSTALLER]


type ProjectListResponseDTO = HomeownerProjectPageDTO | InstallerProjectPageDTO


def installer_project(project: Project) -> InstallerProjectDTO:
    return {
        "id": project.pk,
        "revision": project.revision,
        "state": project.state_id,
        "zip_code": project.zip_code,
        "roof_type": project.roof_type,
        "average_monthly_electric_bill": format(
            project.average_monthly_electric_bill, ".2f"
        ),
    }


def homeowner_project(project: Project) -> HomeownerProjectDTO:
    return {
        **installer_project(project),
        "street_address": project.street_address,
        "note": project.note,
        "status": project.status,
    }
