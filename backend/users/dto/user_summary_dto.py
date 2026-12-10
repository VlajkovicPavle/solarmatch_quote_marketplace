from typing import Literal, TypedDict

from users.access.actor import Role
from users.models import User


class UserSummaryFields(TypedDict):
    id: int
    email: str
    name: str
    surname: str


class HomeownerUserSummaryDTO(UserSummaryFields):
    type: Literal[Role.HOMEOWNER]


class InstallerUserSummaryDTO(UserSummaryFields):
    type: Literal[Role.INSTALLER]
    company_name: str | None


UserSummaryDTO = HomeownerUserSummaryDTO | InstallerUserSummaryDTO


def from_user(user: User) -> UserSummaryDTO:
    fields: UserSummaryFields = {
        "id": user.pk,
        "email": user.email,
        "name": user.name,
        "surname": user.surname,
    }
    if user.homeowner_id is not None:
        return {**fields, "type": Role.HOMEOWNER}
    return {
        **fields,
        "type": Role.INSTALLER,
        "company_name": user.installer.company_name,
    }
