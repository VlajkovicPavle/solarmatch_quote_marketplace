from dataclasses import dataclass


class UserFilters:
    @dataclass(frozen=True)
    class ById:
        user_id: int

    @dataclass(frozen=True)
    class ByEmail:
        email: str


type UserFilter = UserFilters.ById | UserFilters.ByEmail
