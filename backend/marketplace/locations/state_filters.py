from dataclasses import dataclass


class StateFilters:
    @dataclass(frozen=True)
    class ByCode:
        code: str

    @dataclass(frozen=True)
    class BySearch:
        search: str
        code: str | None = None
