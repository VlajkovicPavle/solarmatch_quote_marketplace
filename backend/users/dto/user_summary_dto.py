from typing import Literal, TypedDict

from users.models import User


class UserSummaryFields(TypedDict):
    id: int
    email: str
    name: str
    surname: str


class HomeownerUserSummaryDTO(UserSummaryFields):
    type: Literal["homeowner"]


class InstallerUserSummaryDTO(UserSummaryFields):
    type: Literal["installer"]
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
        return {**fields, "type": "homeowner"}
    return {**fields, "type": "installer", "company_name": user.installer.company_name}
