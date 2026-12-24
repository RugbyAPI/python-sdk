from __future__ import annotations

from typing import Any, Optional

import httpx
import pytest

import rugbyapi


class Queue:
    """Answers from a queue and records every request, so the tests need no network and no key."""

    def __init__(self) -> None:
        self.answers: list[Any] = []
        self.requests: list[httpx.Request] = []

    def json(self, status: int, body: Any, headers: Optional[dict[str, str]] = None) -> None:
        self.answers.append(httpx.Response(status, json=body, headers=headers or {}))

    def page(self, data: Any, **beside: Any) -> None:
        self.json(200, {"count": len(data), **beside, "data": data})

    def error(self, status: int, code: str, headers: Optional[dict[str, str]] = None, **more: Any) -> None:
        self.json(status, {"error": {"code": code, "message": "Said plainly.", **more}}, headers)

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        a = self.answers.pop(0)
        if isinstance(a, Exception):
            raise a
        return a

    def query(self, n: int = -1) -> dict[str, str]:
        return dict(self.requests[n].url.params)

    def path(self, n: int = -1) -> str:
        return self.requests[n].url.raw_path.decode().split("?")[0]


@pytest.fixture
def q() -> Queue:
    return Queue()


@pytest.fixture
def slept() -> list[float]:
    return []


@pytest.fixture
def rugby(q: Queue, slept: list[float]) -> rugbyapi.Client:
    c = rugbyapi.Client("key_test", http_client=httpx.Client(transport=httpx.MockTransport(q.handler)))
    c._sleep = slept.append  # type: ignore[assignment]
    return c


@pytest.fixture
def arugby(q: Queue, slept: list[float]) -> rugbyapi.AsyncClient:
    c = rugbyapi.AsyncClient("key_test", http_client=httpx.AsyncClient(transport=httpx.MockTransport(q.handler)))

    async def sleep(s: float) -> None:
        slept.append(s)

    c._sleep = sleep  # type: ignore[assignment]
    return c
