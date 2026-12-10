from dataclasses import dataclass
from enum import StrEnum


class Role(StrEnum):
    HOMEOWNER = "homeowner"
    INSTALLER = "installer"


@dataclass(frozen=True, slots=True)
class Actor:
    role: Role
    profile_id: int
