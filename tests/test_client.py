from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import rugbyapi
from rugbyapi import (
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


def test_sends_the_key_as_a_bearer_token_and_never_in_the_address(rugby, q):
    q.json(200, {"plan": "free"})
    rugby.account.usage()
    r = q.requests[0]
    assert r.headers["Authorization"] == "Bearer key_test"
    assert str(r.url) == "https://api.rugbyapi.com/v1/usage"
    assert "key_test" not in repr(rugby)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("RUGBY_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(RugbyAPIError, match="free key"):
            rugbyapi.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("RUGBY_API_KEY", " key_env ")
    assert rugbyapi.Client()._headers["Authorization"] == "Bearer key_env"


def test_values_are_sent_as_the_api_reads_them(rugby, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    rugby.matches.list(date(2026, 12, 1), late, status="finished", page=2)
    assert q.query() == {"date_from": "2026-12-01", "date_to": "2026-12-20", "status": "finished", "page": "2"}
    for include in (["lineups", "timeline"], ("lineups", "timeline"), "lineups,timeline"):
        q.json(200, {"id": "mt_1"})
        rugby.matches.get("mt_1", include=include)
        assert q.query() == {"include": "lineups,timeline"}


def test_ids_are_escaped_and_required(rugby, q):
    q.json(200, {})
    rugby.teams.get("a/b c?")
    assert q.path() == "/v1/teams/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="id is required"):
        rugby.teams.get("")


def test_one_thing_is_the_answer_itself(rugby, q):
    q.json(200, {"id": "tm_2SF953S", "name": "Bristol", "short_name": None},
           {"x-ratelimit-limit": "50", "x-ratelimit-remaining": "49", "x-ratelimit-reset": "1798243200"})
    t = rugby.teams.get("tm_2SF953S")
    assert t["name"] == "Bristol" and t.get("tag", "-") == "-" and "name" in t and t.meta == {}
    assert t.rate_limit == rugbyapi.RateLimit(50, 49, 1798243200) == rugby.last_rate_limit
    assert t.to_dict() == {"id": "tm_2SF953S", "name": "Bristol", "short_name": None}
    assert list(t.items()) == [] and not t.has_more


def test_a_list_keeps_what_came_beside_it(rugby, q):
    body = {"team": {"id": "tm_1"}, "form": "WL", "count": 2, "data": [{"result": "W"}, {"result": "L"}]}
    q.json(200, body)
    f = rugby.teams.form("tm_1", last=2)
    assert [m["result"] for m in f] == ["W", "L"] and len(f) == 2 and f.meta["form"] == "WL"
    assert f.to_dict() == body and f.rate_limit == rugbyapi.RateLimit(None, None, None)


def test_an_analysis_gives_its_figures_and_keeps_its_notes(rugby, q):
    q.json(200, {"analysis": "crowds", "scope": {"team": None}, "notes": ["n"], "data": {"matches": 3}})
    a = rugby.analytics.crowds(competition="cp_1")
    assert a["matches"] == 3 and a.meta["notes"] == ["n"] and list(a.items()) == []


def test_items_walk_every_page_with_the_same_filters(rugby, q):
    q.page([1, 2], page=1, pages=3, total=5)
    q.page([3, 4], page=2, pages=3, total=5)
    q.page([5], page=3, pages=3, total=5)
    assert list(rugby.seasons.matches("ss_1").items()) == [1, 2, 3, 4, 5]
    assert (q.path(), q.query()) == ("/v1/seasons/ss_1/matches", {"page": "3"})
    q.page([2], page=2, pages=3)
    q.page([3], page=3, pages=3)
    assert list(rugby.matches.list(team="tm_1", page=2).items()) == [2, 3]
    assert q.query() == {"team": "tm_1", "page": "3"}


def test_a_players_matches_go_on_past_the_first_page(rugby, q):
    q.page([1, 2], page=1, pages=2, total=3)
    q.page([3], page=2, pages=2, total=3)
    got = rugby.players.matches("pl_1")
    assert got.has_more and got.meta["total"] == 3 and list(got.items()) == [1, 2, 3]
    assert (q.path(), q.query()) == ("/v1/players/pl_1/matches", {"page": "2"})


def test_events_take_several_kinds_and_a_yes_or_no(rugby, q):
    q.page([], page=1, pages=1)
    rugby.matches.events(["try", "penalty_try"], team="tm_1", minute_from=78, took_lead=True)
    assert (q.path(), q.query()) == ("/v1/events", {"type": "try,penalty_try", "team": "tm_1", "minute_from": "78", "took_lead": "true"})


def test_items_stop_at_max_without_fetching_more(rugby, q):
    q.page([1, 2, 3], page=1, pages=2)
    assert list(rugby.matches.list().items(max=3)) == [1, 2, 3]
    assert list(rugbyapi.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


@pytest.mark.parametrize("status,code,cls", [
    (400, "key_in_address", ValidationError),
    (401, "invalid_key", AuthenticationError),
    (403, "plan_required", PlanRequiredError),
    (404, "bad_id", NotFoundError),
    (405, "method_not_allowed", APIError),
    (422, "unknown_parameter", ValidationError),
    (429, "daily_limit", RateLimitError),
])
def test_errors_become_exceptions_at_once(rugby, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "3600"}, plan="archive", upgrade="https://rugbyapi.com/pricing",
            resets_utc="2026-12-26T00:00:00Z")
    with pytest.raises(cls) as e:
        rugby.matches.get("mt_1")
    assert (type(e.value), e.value.status, e.value.code, str(e.value)) == (cls, status, code, "Said plainly.")
    if isinstance(e.value, PlanRequiredError):
        assert (e.value.plan, e.value.upgrade) == ("archive", "https://rugbyapi.com/pricing")
    if isinstance(e.value, RateLimitError):
        assert (e.value.resets_utc, e.value.retry_after) == ("2026-12-26T00:00:00Z", 3600)
    assert slept == [] and len(q.requests) == 1


def test_an_answer_that_is_not_json_is_still_an_error(rugby, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        rugby.archive.status()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        rugby.archive.status()
    assert e.value.code == "bad_response"


def test_server_errors_and_lost_connections_are_retried_then_raised(rugby, q, slept):
    q.error(503, "archive_unavailable", {"retry-after": "7"})
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert rugby.matches.results().data == [5] and slept[0] == 7.0 and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        rugby.matches.results()


def test_a_wait_longer_than_allowed_is_raised_not_slept(rugby, q, slept):
    q.error(503, "not_available", {"retry-after": "3600"})
    with pytest.raises(ServerError):
        rugby.matches.results()
    assert slept == []


def test_any_path_can_be_asked_for_directly(rugby, q):
    q.page([])
    rugby.get("v1/teams/{id}/matches", {"id": "tm_1", "season": "ss_1"})
    assert (q.path(), q.query()) == ("/v1/teams/tm_1/matches", {"season": "ss_1"})
