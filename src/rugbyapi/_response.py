"""Answers from the API, and the limits they report."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, AsyncIterator, Awaitable, Callable, Iterator, Optional

import httpx

__all__ = ["RateLimit", "Response", "AsyncResponse"]


@dataclass(frozen=True)
class RateLimit:
    """The key's limits as an answer reported them. ``None`` where the answer did not say."""

    limit: Optional[int]
    """Lookups a day on this plan."""
    remaining: Optional[int]
    """Lookups left today."""
    reset: Optional[int]
    """When the count starts again, as a Unix time."""

    @classmethod
    def from_headers(cls, headers: httpx.Headers) -> "RateLimit":
        def num(name: str) -> Optional[int]:
            v = headers.get(name)
            return int(v) if v is not None and v.isdigit() else None

        return cls(num("x-ratelimit-limit"), num("x-ratelimit-remaining"), num("x-ratelimit-reset"))


class _Base:
    """What every answer carries: its data, what came beside it, and what the headers say."""

    __slots__ = ("data", "meta", "http")

    def __init__(self, data: Any, meta: dict[str, Any], http: httpx.Response) -> None:
        self.data = data
        self.meta = meta
        self.http = http

    @property
    def rate_limit(self) -> RateLimit:
        return RateLimit.from_headers(self.http.headers)

    @property
    def next_page_number(self) -> Optional[int]:
        """The number of the next page, or ``None`` on the last one."""
        page, pages = self.meta.get("page"), self.meta.get("pages")
        return page + 1 if isinstance(page, int) and isinstance(pages, int) and page < pages else None

    def to_dict(self) -> dict[str, Any]:
        """The answer as the API sent it."""
        return {**self.meta, "data": self.data} if self.meta else dict(self.data) if isinstance(self.data, dict) else {"data": self.data}

    # The answer behaves like its data.
    def __getitem__(self, key: Any) -> Any:
        return self.data[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default) if isinstance(self.data, dict) else default

    def __iter__(self) -> Iterator[Any]:
        return iter(self.data if isinstance(self.data, (list, dict)) else [])

    def __len__(self) -> int:
        return len(self.data) if isinstance(self.data, (list, dict)) else 0

    def __contains__(self, key: Any) -> bool:
        return isinstance(self.data, (list, dict)) and key in self.data

    def __bool__(self) -> bool:
        return True

    def __repr__(self) -> str:
        n = f"{len(self)} items" if isinstance(self.data, list) else type(self.data).__name__
        return f"<{type(self).__name__} {n}>"

    def _rows(self) -> list[Any]:
        return self.data if isinstance(self.data, list) else []


class Response(_Base):
    """One answer. For lists, :meth:`items` walks every page for you."""

    __slots__ = ("_next",)

    def __init__(self, data: Any, meta: dict[str, Any], http: httpx.Response,
                 next_page: Optional[Callable[[int], "Response"]] = None) -> None:
        super().__init__(data, meta, http)
        self._next = next_page

    @property
    def has_more(self) -> bool:
        return self._next is not None and self.next_page_number is not None

    def next_page(self) -> Optional["Response"]:
        """The next page, or ``None`` on the last one."""
        n = self.next_page_number
        return self._next(n) if n is not None and self._next is not None else None

    def pages(self) -> Iterator["Response"]:
        """Every page, this one first."""
        page: Optional[Response] = self
        while page is not None:
            yield page
            page = page.next_page()

    def items(self, max: Optional[int] = None) -> Iterator[Any]:  # noqa: A002 - reads naturally at the call
        """Every row of every page, fetched as you go, so memory stays flat however long the list."""
        n = 0
        if max is not None and max <= 0:
            return
        for page in self.pages():
            for item in page._rows():
                yield item
                n += 1
                if n == max:
                    return


class AsyncResponse(_Base):
    """One answer from :class:`~rugbyapi.AsyncClient`. :meth:`items` is an async iterator over every page."""

    __slots__ = ("_next",)

    def __init__(self, data: Any, meta: dict[str, Any], http: httpx.Response,
                 next_page: Optional[Callable[[int], Awaitable["AsyncResponse"]]] = None) -> None:
        super().__init__(data, meta, http)
        self._next = next_page

    @property
    def has_more(self) -> bool:
        return self._next is not None and self.next_page_number is not None

    async def next_page(self) -> Optional["AsyncResponse"]:
        """The next page, or ``None`` on the last one."""
        n = self.next_page_number
        return await self._next(n) if n is not None and self._next is not None else None

    async def pages(self) -> AsyncIterator["AsyncResponse"]:
        """Every page, this one first."""
        page: Optional[AsyncResponse] = self
        while page is not None:
            yield page
            page = await page.next_page()

    async def items(self, max: Optional[int] = None) -> AsyncIterator[Any]:  # noqa: A002
        """Every row of every page, fetched as you go."""
        n = 0
        if max is not None and max <= 0:
            return
        async for page in self.pages():
            for item in page._rows():
                yield item
                n += 1
                if n == max:
                    return
