from __future__ import annotations

import pytest

from rugbyapi import RateLimitError


@pytest.mark.asyncio
async def test_pages_and_filters(arugby, q):
    q.page([1], page=1, pages=2)
    q.page([2], page=2, pages=2)
    page = await arugby.matches.list(team="tm_1")
    assert [m async for m in page.items()] == [1, 2]
    assert q.query() == {"team": "tm_1", "page": "2"}


@pytest.mark.asyncio
async def test_items_stop_at_max_without_fetching_more(arugby, q):
    q.page([1, 2, 3], page=1, pages=2)
    page = await arugby.seasons.matches("ss_1")
    assert [m async for m in page.items(max=2)] == [1, 2] and len(q.requests) == 1
    assert page.has_more


@pytest.mark.asyncio
async def test_tries_again_after_a_server_error_but_not_once_the_day_is_spent(arugby, q, slept):
    q.error(503, "archive_unavailable", {"retry-after": "2"})
    q.json(200, {"name": "Bristol"})
    assert (await arugby.teams.get("tm_2SF953S"))["name"] == "Bristol"
    q.error(429, "daily_limit", {"retry-after": "2"})
    with pytest.raises(RateLimitError):
        await arugby.teams.get("tm_2SF953S")
    assert slept == [2.0]
