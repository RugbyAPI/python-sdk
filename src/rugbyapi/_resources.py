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
             include: Optional[Union[str, Sequence[str]]] = None, page: Optional[int] = None,
             tz: Optional[str] = None, timeline: Optional[Union[str, Sequence[str]]] = None,
             lineups: Optional[Union[str, Sequence[str]]] = None, sort: Optional[str] = None,
             code: Optional[str] = None, gender: Optional[str] = None, age_grade: Optional[str] = None) -> R:
        """``GET /v1/matches``: every match in a range of dates, newest first, 50 a page. The range starts yesterday
        and runs seven days when left out, and can be up to 366 days. ``status`` is ``scheduled``, ``finished``,
        ``postponed`` or ``cancelled``. ``include`` adds ``venue``, ``half_time``, ``context`` or ``quality`` to every
        match. ``timeline`` and ``lineups`` keep the matches that are ``complete`` there, and ``sort`` is
        ``date_desc`` or ``date_asc``. Free key."""
        return self._get("/v1/matches", date_from=date_from, date_to=date_to, competition=competition, team=team,
                         status=status, include=include, page=page, tz=tz, timeline=timeline, lineups=lineups,
                         sort=sort, code=code, gender=gender, age_grade=age_grade)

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

    def availability(self, match_id: str) -> R:
        """``GET /v1/matches/{id}/availability``: who is banned or listed injured for a match, by side. Held for some
        competitions only, and ``meta["sides"]`` says so for each club."""
        return self._get("/v1/matches/{id}/availability", id=match_id)

    def milestones(self, match_id: str) -> R:
        """``GET /v1/matches/{id}/milestones``: every player of both squads with his age, how often he has played for
        the side and what was a first or a landmark for him."""
        return self._get("/v1/matches/{id}/milestones", id=match_id)

    def events(self, type: Optional[Union[str, Sequence[str]]] = None, *, competition: Optional[str] = None,
               season: Optional[str] = None, team: Optional[str] = None, opponent: Optional[str] = None,
               player: Optional[str] = None, minute_from: Optional[int] = None, minute_to: Optional[int] = None,
               took_lead: Optional[bool] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
               page: Optional[int] = None) -> R:
        """``GET /v1/events``: tries, kicks and cards across every match of a competition, a season, a team or a
        player, newest first, 50 a page. Each comes with the score before and after it."""
        return self._get("/v1/events", type=type, competition=competition, season=season, team=team,
                         opponent=opponent, player=player, minute_from=minute_from, minute_to=minute_to,
                         took_lead=took_lead, date_from=date_from, date_to=date_to, page=page)

    def fixtures(self, days: Optional[int] = None, *, competition: Optional[str] = None,
                 include: Optional[Union[str, Sequence[str]]] = None, tz: Optional[str] = None,
                 code: Optional[str] = None, gender: Optional[str] = None, age_grade: Optional[str] = None) -> R:
        """``GET /v1/fixtures``: matches still to be played, nearest first. ``days`` is 1 to 60, and 7 when left out.
        Free key."""
        return self._get("/v1/fixtures", days=days, competition=competition, include=include, tz=tz, code=code,
                         gender=gender, age_grade=age_grade)

    def results(self, since: Optional[Day] = None, *, competition: Optional[str] = None, code: Optional[str] = None,
                gender: Optional[str] = None, age_grade: Optional[str] = None) -> R:
        """``GET /v1/results``: finished matches since a date, newest first. Left out, the date is yesterday on a free
        key and seven days ago on a paid plan. Free key."""
        return self._get("/v1/results", since=since, competition=competition, code=code, gender=gender,
                         age_grade=age_grade)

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

    def list(self, region: Optional[str] = None, *, code: Optional[str] = None, gender: Optional[str] = None,
             age_grade: Optional[str] = None) -> R:
        """``GET /v1/competitions``: every competition, with its seasons and how deep the data goes. ``code`` is
        ``union``, ``sevens`` or ``league``. Free key."""
        return self._get("/v1/competitions", region=region, code=code, gender=gender, age_grade=age_grade)

    def seasons(self, competition_id: str) -> R:
        """``GET /v1/competitions/{id}/seasons``: every season of a competition, newest first. Free key."""
        return self._get("/v1/competitions/{id}/seasons", id=competition_id)


class Seasons(_Resource[R]):
    """One season: its table and its matches."""

    def standings(self, season_id: str) -> R:
        """``GET /v1/seasons/{id}/standings``: the league table, with bonus points. A free key reads the current season.
        Free key."""
        return self._get("/v1/seasons/{id}/standings", id=season_id)

    def live_standings(self, season_id: str) -> R:
        """``GET /v1/seasons/{id}/standings/live``: the league table as it would stand if the matches in play ended
        now. Live."""
        return self._get("/v1/seasons/{id}/standings/live", id=season_id)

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

    def matches(self, team_id: str, season: Optional[str] = None, *, competition: Optional[str] = None,
                status: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                side: Optional[str] = None, page: Optional[int] = None) -> R:
        """``GET /v1/teams/{id}/matches``: a team's results and fixtures, newest first, 50 a page."""
        return self._get("/v1/teams/{id}/matches", id=team_id, season=season, competition=competition, status=status,
                         date_from=date_from, date_to=date_to, side=side, page=page)

    def head_to_head(self, team_a: str, team_b: str) -> R:
        """``GET /v1/head-to-head``: every meeting of two teams, newest first, with the record in ``meta["summary"]``."""
        return self._get("/v1/head-to-head", team_a=team_a, team_b=team_b)

    def rankings(self, as_of: Optional[Day] = None, *, type: Optional[str] = None, competition: Optional[str] = None,
                 team: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                 page: Optional[int] = None, code: Optional[str] = None, gender: Optional[str] = None) -> R:
        """``GET /v1/rankings``: the API's own ratings of the men's national sides, from every Test since 1871, now or
        on a date. ``type`` as ``club`` rates clubs, and a ``team`` beside it gives that club match by match in
        ``history``. Free key."""
        return self._get("/v1/rankings", as_of=as_of, type=type, competition=competition, team=team,
                         date_from=date_from, date_to=date_to, page=page, code=code, gender=gender)


class Players(_Resource[R]):
    """Players: profiles, seasons, careers and matches."""

    def get(self, player_id: str) -> R:
        """``GET /v1/players/{id}``: a player's profile, with position, team, height and weight where known."""
        return self._get("/v1/players/{id}", id=player_id)

    def list(self, *, team: Optional[str] = None, competition: Optional[str] = None, level: Optional[str] = None,
             also_level: Optional[str] = None, born_from: Optional[Day] = None, born_to: Optional[Day] = None,
             nationality: Optional[str] = None, position: Optional[str] = None, min_apps: Optional[int] = None,
             sort: Optional[str] = None, page: Optional[int] = None) -> R:
        """``GET /v1/players``: players by birth date, nationality, position, side, competition or level, 50 a page.
        ``level`` and ``also_level`` are ``national``, ``national_second``, ``national_sevens``, ``age_grade``,
        ``invitational`` or ``club``."""
        return self._get("/v1/players", team=team, competition=competition, level=level, also_level=also_level,
                         born_from=born_from, born_to=born_to, nationality=nationality, position=position,
                         min_apps=min_apps, sort=sort, page=page)

    def seasons(self, player_id: str) -> R:
        """``GET /v1/players/{id}/seasons``: appearances, starts, tries, kicks, cards and points by season."""
        return self._get("/v1/players/{id}/seasons", id=player_id)

    def career(self, player_id: str) -> R:
        """``GET /v1/players/{id}/career``: totals for each competition, and for the whole career in ``meta["totals"]``."""
        return self._get("/v1/players/{id}/career", id=player_id)

    def matches(self, player_id: str, *, page: Optional[int] = None) -> R:
        """``GET /v1/players/{id}/matches``: every match a player was named in, newest first, 50 a page, with shirt,
        role and points. ``meta["total"]`` has the number of all of them."""
        return self._get("/v1/players/{id}/matches", id=player_id, page=page)

    def sides(self, player_id: str) -> R:
        """``GET /v1/players/{id}/sides``: every club and national side a player has been named for, with the dates,
        oldest first."""
        return self._get("/v1/players/{id}/sides", id=player_id)

    def suspensions(self, *, competition: Optional[str] = None, season: Optional[str] = None,
                    team: Optional[str] = None, player: Optional[str] = None, outcome: Optional[str] = None,
                    date_from: Optional[Day] = None, date_to: Optional[Day] = None, page: Optional[int] = None) -> R:
        """``GET /v1/suspensions``: who was banned, for how long and for what, newest match first, 50 a page. Held for
        some competitions only."""
        return self._get("/v1/suspensions", competition=competition, season=season, team=team, player=player,
                         outcome=outcome, date_from=date_from, date_to=date_to, page=page)

    def injuries(self, *, team: Optional[str] = None, player: Optional[str] = None, status: Optional[str] = None,
                 page: Optional[int] = None) -> R:
        """``GET /v1/injuries``: who is listed injured now in the NRL, with what and when he may be back. ``status``
        as ``past`` gives those who have left the list."""
        return self._get("/v1/injuries", team=team, player=player, status=status, page=page)


class Referees(_Resource[R]):
    """Referees: their record and their matches."""

    def get(self, referee_id: str) -> R:
        """``GET /v1/referees/{id}``: a referee's matches in all and by competition, with home wins, close games,
        points, penalty goals and cards a match."""
        return self._get("/v1/referees/{id}", id=referee_id)

    def matches(self, referee_id: str, *, competition: Optional[str] = None, team: Optional[str] = None,
                page: Optional[int] = None) -> R:
        """``GET /v1/referees/{id}/matches``: every match a referee has taken or is named for, newest first, 50 a
        page."""
        return self._get("/v1/referees/{id}/matches", id=referee_id, competition=competition, team=team, page=page)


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

    def changes(self, since: Optional[str] = None, *, type: Optional[str] = None, competition: Optional[str] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/changes``: what has changed since a moment, oldest first. Give ``since`` once, as
        ``2026-12-25T18:00:00Z``, and after that ``meta["next_cursor"]`` as ``cursor``. ``meta["has_more"]`` says when
        more waits."""
        return self._get("/v1/changes", since=since, type=type, competition=competition, cursor=cursor)

    def coverage(self, *, competition: Optional[str] = None, region: Optional[str] = None,
                 country: Optional[str] = None, code: Optional[str] = None, year: Optional[int] = None,
                 by: Optional[str] = None, page: Optional[int] = None) -> R:
        """``GET /v1/coverage``: how many matches and results are held, and how many carry each kind of detail, 50
        rows a page. ``by`` is ``competition``, ``year``, ``region`` or ``code``. Free key."""
        return self._get("/v1/coverage", competition=competition, region=region, country=country, code=code,
                         year=year, by=by, page=page)

    def codes(self) -> R:
        """``GET /v1/codes``: what is held of rugby union, sevens and rugby league. Free key."""
        return self._get("/v1/codes")


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, lookups used today and what is left. It does not count as one. Free key."""
        return self._get("/v1/usage")

    def faq(self, q: Optional[str] = None, *, group: Optional[str] = None, per_page: Optional[int] = None,
            page: Optional[int] = None) -> R:
        """``GET /v1/faq``: answers about keys, plans, limits, errors and the data, found by a question in plain
        words. It does not count as a lookup. Free key."""
        return self._get("/v1/faq", q=q, group=group, per_page=per_page, page=page)
