"""Every exception this package raises extends :class:`RugbyAPIError`, so one ``except`` covers them all."""

from __future__ import annotations

from typing import Any, Mapping, Optional

import httpx

__all__ = [
    "RugbyAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "PlanRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "ServerError",
]


class RugbyAPIError(Exception):
    """The base of every error this package raises."""


class ConnectionError(RugbyAPIError):  # noqa: A001 - our own, under rugbyapi
    """No answer came back: DNS, TLS, a dropped connection or the timeout. Retried before it is raised."""


class APIError(RugbyAPIError):
    """The API answered with an error: a ``code`` that does not change, and a ``message`` written for people."""

    def __init__(self, message: str, *, status: int, code: str, error: Mapping[str, Any],
                 response: Optional[httpx.Response] = None) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code
        self.error = dict(error)
        self.response = response

    def __repr__(self) -> str:
        return f"{type(self).__name__}(status={self.status}, code={self.code!r})"


class AuthenticationError(APIError):
    """401: no key, or one the API does not recognise. Get a free key at https://rugbyapi.com/documentation/free-key."""


class PlanRequiredError(APIError):
    """403 ``plan_required``: the endpoint, or the dates asked for, are on a bigger plan than the key's."""

    @property
    def plan(self) -> Any:
        """The plan that opens it: ``archive`` or ``live``."""
        return self.error.get("plan")

    @property
    def upgrade(self) -> Any:
        """Where to change plan."""
        return self.error.get("upgrade")


class NotFoundError(APIError):
    """404: nothing has that id, or there is no such endpoint."""


class ValidationError(APIError):
    """400 or 422: a parameter is missing, malformed or not one the endpoint takes. The message names it."""


class RateLimitError(APIError):
    """429 ``daily_limit``: today's lookups are used. Never retried, as the count starts again at 00:00 UTC."""

    @property
    def resets_utc(self) -> Any:
        """When lookups are answered again."""
        return self.error.get("resets_utc")

    @property
    def retry_after(self) -> Optional[float]:
        """The same, in seconds from now."""
        v = self.response.headers.get("retry-after") if self.response is not None else None
        try:
            return float(v) if v is not None else None
        except ValueError:
            return None


class ServerError(APIError):
    """5xx: something went wrong on the API's side. Retried before it is raised."""


def error_from_response(r: httpx.Response) -> APIError:
    """Maps an error answer to the most specific exception."""
    try:
        body = r.json()
    except ValueError:
        body = None
    found = body.get("error") if isinstance(body, dict) else None
    err: Mapping[str, Any] = found if isinstance(found, dict) else {}
    s = r.status_code
    code = str(err.get("code") or f"http_{s}")
    message = str(err.get("message") or f"The API answered HTTP {s}.")
    cls: type[APIError] = APIError
    if s == 401:
        cls = AuthenticationError
    elif s == 403:
        cls = PlanRequiredError
    elif s == 404:
        cls = NotFoundError
    elif s in (400, 422):
        cls = ValidationError
    elif s == 429:
        cls = RateLimitError
    elif s >= 500:
        cls = ServerError
    return cls(message, status=s, code=code, error=err, response=r)
