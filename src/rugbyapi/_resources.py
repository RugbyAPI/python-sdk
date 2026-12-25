"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~rugbyapi.Client` a call returns a :class:`~rugbyapi.Response`, on :class:`~rugbyapi.AsyncClient` an
awaitable :class:`~rugbyapi.AsyncResponse`.

"Free key" in a description means a free key opens it, for yesterday, today and the fixtures ahead. "Live" means it
needs the Live plan. Everything else needs the Archive plan, and Live opens it too: https://rugbyapi.com/pricing

Ids look like ``mt_2J3WBQA`` and never change. ``archive.search()`` finds them by name.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Generic, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        return self._c.get(path, params)  # type: ignore[no-any-return]


class Matches(_Resource[R]):
    """Results, fixtures, lineups and scoring timelines."""

    def list(self, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
             competition: Optional[str] = None, team: Optional[str] = None, status: Optional[str] = None,
             include: Optional[Union[str, Sequence[str]]] = None, page: Optional[int] = None) -> R:
        """``GET /v1/matches``: every match in a range of dates, newest first, 50 a page. The range starts yesterday and
        runs seven days when left out, and can be up to 366 days. ``status`` is ``scheduled``, ``finished``, ``postponed``
        or ``cancelled``. ``include`` adds ``venue``, ``half_time``, ``context`` or
        ``quality`` to every match. Free key."""
        return self._get("/v1/matches", date_from=date_from, date_to=date_to, competition=competition, team=team,
                         status=status, include=include, page=page)

    def get(self, match_id: str, include: Union[str, Sequence[str], None] = None) -> R:
        """``GET /v1/matches/{id}``: one match in full, with venue, referee, half time and how complete it is. ``include``
        adds ``lineups``, ``timeline`` or both, on the Archive plan. Free key."""
        return self._get("/v1/matches/{id}", id=match_id, include=include)

    def lineups(self, match_id: str) -> R:
        """``GET /v1/matches/{id}/lineups``: both matchday squads, with shirt, role, position and captain."""
        return self._get("/v1/matches/{id}/lineups", id=match_id)

    def timeline(self, match_id: str, type: Optional[str] = None) -> R:  # noqa: A002 - the API's name
        """``GET /v1/matches/{id}/timeline``: every try, kick and card to the minute, with the player and the score after
        it. ``type`` is ``try``, ``penalty_try``, ``conversion``, ``penalty_goal``, ``drop_goal``, ``yellow_card`` or
        ``red_card``."""
        return self._get("/v1/matches/{id}/timeline", id=match_id, type=type)

    def stats(self, match_id: str, side: Optional[str] = None, *, player: Optional[str] = None) -> R:
        """``GET /v1/matches/{id}/stats``: possession, territory, tackles, line breaks, carries, turnovers, scrums,
        line-outs and penalties for each side, and the figures of each player. ``side`` is ``home`` or ``away``."""
        return self._get("/v1/matches/{id}/stats", id=match_id, side=side, player=player)

    def fixtures(self, days: Optional[int] = None, *, competition: Optional[str] = None,
                 include: Optional[Union[str, Sequence[str]]] = None) -> R:
        """``GET /v1/fixtures``: matches still to be played, nearest first. ``days`` is 1 to 60, and 7 when left out.
        Free key."""
        return self._get("/v1/fixtures", days=days, competition=competition, include=include)

    def results(self, since: Optional[Day] = None, *, competition: Optional[str] = None) -> R:
        """``GET /v1/results``: finished matches since a date, newest first. Left out, the date is yesterday on a free key
        and seven days ago on a paid plan. Free key."""
        return self._get("/v1/results", since=since, competition=competition)

    def today(self, tz: Optional[str] = None) -> R:
        """``GET /v1/matches/today``: today's matches in a time zone such as ``Europe/London``, with the kickoff in local
        time. Live."""
        return self._get("/v1/matches/today", tz=tz)

    def live(self, *, competition: Optional[str] = None, team: Optional[str] = None,
             match: Optional[str] = None) -> R:
        """``GET /v1/matches/live``: the matches being played now, with the score, the clock and every try, kick and
        card so far. Live."""
        return self._get("/v1/matches/live", competition=competition, team=team, match=match)


class Competitions(_Resource[R]):
    """Competitions, and the seasons held for each."""

    def list(self, region: Optional[str] = None, *, code: Optional[str] = None) -> R:
        """``GET /v1/competitions``: every competition, with its seasons and how deep the data goes. ``code`` is
        ``union``, ``sevens`` or ``league``. Free key."""
        return self._get("/v1/competitions", region=region, code=code)

    def seasons(self, competition_id: str) -> R:
        """``GET /v1/competitions/{id}/seasons``: every season of a competition, newest first. Free key."""
        return self._get("/v1/competitions/{id}/seasons", id=competition_id)


class Seasons(_Resource[R]):
    """One season: its table and its matches."""

    def standings(self, season_id: str) -> R:
        """``GET /v1/seasons/{id}/standings``: the league table, with bonus points. A free key reads the current season.
        Free key."""
        return self._get("/v1/seasons/{id}/standings", id=season_id)

    def matches(self, season_id: str, *, round: Optional[str] = None, stage: Optional[str] = None,  # noqa: A002
                pool: Optional[int] = None, include: Optional[Union[str, Sequence[str]]] = None,
                page: Optional[int] = None) -> R:
        """``GET /v1/seasons/{id}/matches``: every fixture and result of a season, oldest first, 50 a page. ``stage`` is
        ``league``, ``pool``, ``playoff`` or ``knockout``."""
        return self._get("/v1/seasons/{id}/matches", id=season_id, round=round, stage=stage, pool=pool,
                         include=include, page=page)

    def rounds(self, season_id: str) -> R:
        """``GET /v1/seasons/{id}/rounds``: a season's rounds in order, with the one being played now, and its pools.
        Free key."""
        return self._get("/v1/seasons/{id}/rounds", id=season_id)

    def players(self, season_id: str, *, team: Optional[str] = None, position: Optional[str] = None,
                min_apps: Optional[int] = None, sort: Optional[str] = None, page: Optional[int] = None) -> R:
        """``GET /v1/seasons/{id}/players``: every player's appearances, tries, kicks, cards and points in a season,
        50 a page. ``sort`` is ``apps``, ``starts``, ``points``, ``tries`` or ``cards``."""
        return self._get("/v1/seasons/{id}/players", id=season_id, team=team, position=position, min_apps=min_apps,
                         sort=sort, page=page)


class Teams(_Resource[R]):
    """Teams: squads, form, matches, head to head and the ratings of the national sides."""

    def get(self, team_id: str) -> R:
        """``GET /v1/teams/{id}``: a team, with the competitions it has played in over the last year. Free key."""
        return self._get("/v1/teams/{id}", id=team_id)

    def squad(self, team_id: str) -> R:
        """``GET /v1/teams/{id}/squad``: every player a team lists now, with position and nationality."""
        return self._get("/v1/teams/{id}/squad", id=team_id)

    def form(self, team_id: str, last: Optional[int] = None) -> R:
        """``GET /v1/teams/{id}/form``: a team's last results, 1 to 20 of them, and the run as one string in
        ``meta["form"]``."""
        return self._get("/v1/teams/{id}/form", id=team_id, last=last)

    def matches(self, team_id: str, season: Optional[str] = None) -> R:
        """``GET /v1/teams/{id}/matches``: a team's results and fixtures, newest first, up to 200."""
        return self._get("/v1/teams/{id}/matches", id=team_id, season=season)

    def head_to_head(self, team_a: str, team_b: str) -> R:
        """``GET /v1/head-to-head``: every meeting of two teams, newest first, with the record in ``meta["summary"]``."""
        return self._get("/v1/head-to-head", team_a=team_a, team_b=team_b)

    def rankings(self, as_of: Optional[Day] = None) -> R:
        """``GET /v1/rankings``: the API's own ratings of the men's national sides, from every Test since 1871, now or on a
        date. Free key."""
        return self._get("/v1/rankings", as_of=as_of)


class Players(_Resource[R]):
    """Players: profiles, seasons, careers and matches."""

    def get(self, player_id: str) -> R:
        """``GET /v1/players/{id}``: a player's profile, with position, team, height and weight where known."""
        return self._get("/v1/players/{id}", id=player_id)

    def seasons(self, player_id: str) -> R:
        """``GET /v1/players/{id}/seasons``: appearances, starts, tries, kicks, cards and points by season."""
        return self._get("/v1/players/{id}/seasons", id=player_id)

    def career(self, player_id: str) -> R:
        """``GET /v1/players/{id}/career``: totals for each competition, and for the whole career in ``meta["totals"]``."""
        return self._get("/v1/players/{id}/career", id=player_id)

    def matches(self, player_id: str) -> R:
        """``GET /v1/players/{id}/matches``: the last 50 matches a player was named in, with shirt, role and points.
        ``meta["total"]`` has the number of all of them."""
        return self._get("/v1/players/{id}/matches", id=player_id)


class Stats(_Resource[R]):
    """The leaders of a season, a match, or a competition over the years. ``season_from`` and ``season_to`` are years, and a
    team narrows any of them."""

    def top_scorers(self, season: Optional[str] = None, *, match: Optional[str] = None, team: Optional[str] = None,
                    competition: Optional[str] = None, season_from: Optional[int] = None,
                    season_to: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/stats/top-scorers``: most points, with how they were scored."""
        return self._get("/v1/stats/top-scorers", season=season, match=match, team=team, competition=competition,
                         season_from=season_from, season_to=season_to, page=page)

    def try_scorers(self, season: Optional[str] = None, *, match: Optional[str] = None, team: Optional[str] = None,
                    competition: Optional[str] = None, season_from: Optional[int] = None,
                    season_to: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/stats/try-scorers``: most tries."""
        return self._get("/v1/stats/try-scorers", season=season, match=match, team=team, competition=competition,
                         season_from=season_from, season_to=season_to, page=page)

    def discipline(self, season: Optional[str] = None, *, match: Optional[str] = None, team: Optional[str] = None,
                   competition: Optional[str] = None, season_from: Optional[int] = None,
                   season_to: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/stats/discipline``: yellow and red cards by player."""
        return self._get("/v1/stats/discipline", season=season, match=match, team=team, competition=competition,
                         season_from=season_from, season_to=season_to, page=page)

    def appearances(self, season: Optional[str] = None, *, match: Optional[str] = None, team: Optional[str] = None,
                    competition: Optional[str] = None, season_from: Optional[int] = None,
                    season_to: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/stats/appearances``: the players named in the most matches for a team or a competition, with the
        first and last of them, 50 a page."""
        return self._get("/v1/stats/appearances", season=season, match=match, team=team, competition=competition,
                         season_from=season_from, season_to=season_to, page=page)


class Analytics(_Resource[R]):
    """Fourteen analyses of a team, a competition or a season. Give at least one of the three. A team can be combined with
    either of the others. The figures come as the answer's data, with ``scope``, ``basis`` and ``notes`` in its meta."""

    def scoring_bands(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                      season: Optional[str] = None) -> R:
        """``GET /v1/analytics/scoring-bands``: when points are scored and conceded, in ten-minute bands. Live."""
        return self._get("/v1/analytics/scoring-bands", team=team, competition=competition, season=season)

    def game_state(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                   season: Optional[str] = None) -> R:
        """``GET /v1/analytics/game-state``: half-time leads, comebacks, lead changes and close games. Live."""
        return self._get("/v1/analytics/game-state", team=team, competition=competition, season=season)

    def bonus_points(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                     season: Optional[str] = None) -> R:
        """``GET /v1/analytics/bonus-points``: how often sides earn the try bonus and the losing bonus. Live."""
        return self._get("/v1/analytics/bonus-points", team=team, competition=competition, season=season)

    def discipline(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                   season: Optional[str] = None) -> R:
        """``GET /v1/analytics/discipline``: cards, and the points they cost while a player is off. Live."""
        return self._get("/v1/analytics/discipline", team=team, competition=competition, season=season)

    def goal_kicking(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                     season: Optional[str] = None) -> R:
        """``GET /v1/analytics/goal-kicking``: conversions landed out of tries scored, by team and by kicker. Live."""
        return self._get("/v1/analytics/goal-kicking", team=team, competition=competition, season=season)

    def bench(self, *, team: Optional[str] = None, competition: Optional[str] = None,
              season: Optional[str] = None) -> R:
        """``GET /v1/analytics/bench``: what replacements add in points, tries and cards. Live."""
        return self._get("/v1/analytics/bench", team=team, competition=competition, season=season)

    def rotation(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                 season: Optional[str] = None) -> R:
        """``GET /v1/analytics/rotation``: players used, changes to the starting side and usual pairings. Live."""
        return self._get("/v1/analytics/rotation", team=team, competition=competition, season=season)

    def home_advantage(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                       season: Optional[str] = None) -> R:
        """``GET /v1/analytics/home-advantage``: home and away win rates and margins. Live."""
        return self._get("/v1/analytics/home-advantage", team=team, competition=competition, season=season)

    def totals(self, *, team: Optional[str] = None, competition: Optional[str] = None,
               season: Optional[str] = None) -> R:
        """``GET /v1/analytics/totals``: total points and winning margins: averages and how they spread. Live."""
        return self._get("/v1/analytics/totals", team=team, competition=competition, season=season)

    def referees(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                 season: Optional[str] = None) -> R:
        """``GET /v1/analytics/referees``: each referee beside the average, for points, cards and close games. Live."""
        return self._get("/v1/analytics/referees", team=team, competition=competition, season=season)

    def weather(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                season: Optional[str] = None) -> R:
        """``GET /v1/analytics/weather``: results by rain, wind and temperature at kickoff. Live."""
        return self._get("/v1/analytics/weather", team=team, competition=competition, season=season)

    def rest_travel(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                    season: Optional[str] = None) -> R:
        """``GET /v1/analytics/rest-travel``: days of rest and distance from home, beside results. Live."""
        return self._get("/v1/analytics/rest-travel", team=team, competition=competition, season=season)

    def first_try(self, *, team: Optional[str] = None, competition: Optional[str] = None,
                  season: Optional[str] = None) -> R:
        """``GET /v1/analytics/first-try``: who scores the first try and when, and how often that side wins. Live."""
        return self._get("/v1/analytics/first-try", team=team, competition=competition, season=season)

    def crowds(self, *, team: Optional[str] = None, competition: Optional[str] = None,
               season: Optional[str] = None) -> R:
        """``GET /v1/analytics/crowds``: attendance by team, ground and season. Live."""
        return self._get("/v1/analytics/crowds", team=team, competition=competition, season=season)


class Archive(_Resource[R]):
    """The archive as a whole: finding things in it, and how fresh it is."""

    def search(self, q: str) -> R:
        """``GET /v1/search``: competitions, teams and players by at least 2 letters of a name, with their ids. Free key."""
        return self._get("/v1/search", q=q)

    def status(self) -> R:
        """``GET /v1/status``: when the archive was last updated, and its newest result. Free key."""
        return self._get("/v1/status")


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, lookups used today and what is left. It does not count as one. Free key."""
        return self._get("/v1/usage")
