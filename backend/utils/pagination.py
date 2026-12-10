from dataclasses import dataclass

from django.db.models import Model, QuerySet

DEFAULT_PAGE_SIZE = 25
MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class PageRequest:
    page: int
    size: int = DEFAULT_PAGE_SIZE

    def __post_init__(self) -> None:
        if type(self.page) is not int or self.page < 1:
            raise ValueError("Page must be a positive integer.")
        if type(self.size) is not int or not 1 <= self.size <= MAX_PAGE_SIZE:
            raise ValueError(f"Page size must be an integer from 1 to {MAX_PAGE_SIZE}.")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


@dataclass(frozen=True)
class PagedFilter[T]:
    page: PageRequest
    criteria: T | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.page, PageRequest):
            raise TypeError("Expected a page request.")


@dataclass(frozen=True)
class Page[T]:
    items: tuple[T, ...]
    page: int
    size: int
    next_page: int | None


def read_page[T: Model](ordered_queryset: QuerySet[T], page: PageRequest) -> Page[T]:
    start = page.offset
    rows = tuple(ordered_queryset[start : start + page.size + 1])
    next_page = page.page + 1 if len(rows) > page.size else None
    return Page(rows[: page.size], page.page, page.size, next_page)
