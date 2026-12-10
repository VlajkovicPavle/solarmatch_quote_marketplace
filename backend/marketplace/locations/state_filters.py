from dataclasses import dataclass


class StateFilters:
    @dataclass(frozen=True)
    class ByCode:
        code: str
