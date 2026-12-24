"""The official Python client for the Rugby API (https://rugbyapi.com).

Rugby union since 1871, sevens and rugby league: results, fixtures, lineups, scoring timelines, league tables, teams,
players, ratings and analytics.

>>> from rugbyapi import Client
>>> rugby = Client("rug_live_...")
>>> for match in rugby.matches.results():
...     print(match["home"]["name"], match["home"]["score"], match["away"]["score"], match["away"]["name"])
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    PlanRequiredError,
    RateLimitError,
    RugbyAPIError,
    ServerError,
    ValidationError,
)
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
    "RugbyAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "PlanRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "ServerError",
    "__version__",
]
