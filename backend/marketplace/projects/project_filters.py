from dataclasses import dataclass


class ProjectFilters:
    @dataclass(frozen=True)
    class ByState:
        state: str
