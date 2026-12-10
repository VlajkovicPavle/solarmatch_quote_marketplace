from abc import ABC, abstractmethod
from typing import Self

from django.core.exceptions import BadRequest
from django.http import QueryDict
from pydantic import BaseModel, ConfigDict

from utils.pagination import PagedFilter, PageRequest


def _parse_integer(value: str) -> int:
    if not value.isascii() or not value.isdecimal():
        raise ValueError("Expected ASCII digits.")
    return int(value)


class PagedListRequestDTO[T](BaseModel, ABC):
    model_config = ConfigDict(strict=True, frozen=True, extra="forbid")

    page: PageRequest

    @classmethod
    def from_query(cls, query: QueryDict) -> Self:
        params = {}
        for name, values in query.lists():
            if len(values) != 1:
                raise BadRequest()
            params[name] = values[0]

        try:
            number = _parse_integer(params.pop("page", "1"))
            size = params.pop("size", None)
            page = (
                PageRequest(number)
                if size is None
                else PageRequest(number, _parse_integer(size))
            )
            return cls.model_validate({"page": page, **params})
        except ValueError:
            raise BadRequest() from None

    def to_filter(self) -> PagedFilter[T]:
        return PagedFilter(self.page, self._criterion())

    @abstractmethod
    def _criterion(self) -> T | None: ...
