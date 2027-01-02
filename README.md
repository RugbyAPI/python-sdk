# Rugby API: Python client

The official Python client for the [Rugby API](https://rugbyapi.com): rugby union results since 1871, sevens and rugby league, with fixtures, lineups, scoring timelines, league tables, teams, players, ratings and analytics.

[Website](https://rugbyapi.com) · [Documentation](https://rugbyapi.com/documentation) · [Get a free key](https://rugbyapi.com/documentation/free-key) · [Plans](https://rugbyapi.com/pricing) · [Support](https://rugbyapi.com/support)

```python
from rugbyapi import Client

rugby = Client("rug_live_...")

for match in rugby.matches.results():
    print(match["competition"]["name"], match["home"]["name"], match["home"]["score"], match["away"]["score"], match["away"]["name"])
```

That runs on the free key.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [find a team](#find-a-team) · [league table](#a-league-table) · [lineups and timeline](#lineups-and-the-scoring-timeline) · [form and head to head](#form-and-head-to-head) · [player career](#a-players-career) · [top scorers](#top-scorers-of-a-season) · [beyond the score](#beyond-the-score) · [late tries, debuts and bans](#late-tries-debuts-and-bans) · [analytics](#analytics) · [Test ratings](#test-ratings) · [pandas](#results-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Union** | Every Test since 1871, and the Six Nations, World Cup, Rugby Championship, Champions Cup, Premiership, Top 14, United Rugby Championship, Super Rugby and more |
| **Sevens and league** | SVNS for men and women, the NRL since 1908 and Super League since 1996 |
| **Women's rugby** | The World Cup, Six Nations, Premiership Women's Rugby, WXV and more |
| **Matches** | Scores, half time, venue, referee, both matchday squads, and every try, kick and card to the minute |
| **Tables** | Standings by season, with bonus points |
| **Teams** | Squads, form, results, fixtures and head to head |
| **Players** | Profiles, seasons, career totals and latest matches |
| **Analytics** | Fourteen analyses, from home advantage and bench impact to referees, weather and rest days |

Older and lower-level matches have fewer details than recent ones. The [coverage page](https://rugbyapi.com/documentation/coverage) says how much is held for each competition.

## Install

```bash
pip install rugbyapi
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://rugbyapi.com/documentation/free-key). No card is needed.
2. Set it as `RUGBY_API_KEY`, or pass it to `Client("rug_live_...")`.
3. Ask for something:

```python
from rugbyapi import Client

with Client() as rugby:
    for m in rugby.matches.fixtures(days=14):
        print(m["date"], m["competition"]["name"], m["home"]["name"], "v", m["away"]["name"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
team = rugby.teams.get("tm_2SF953S")
team["name"]                          # "Bristol"
team.data                             # the plain dict

form = rugby.teams.form("tm_2SF953S")
len(form)                             # 5 matches
form.meta["form"]                     # "WLWLW", and whatever else came beside the list
form.rate_limit.remaining             # lookups left today
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

16 of the 60 endpoints here, marked **Free** in [the table below](#every-endpoint), with 50 lookups a day. Matches on it run from yesterday to every fixture ahead, in every competition. Current league tables, teams, Test ratings and search are open too.

A call your plan does not reach raises `PlanRequiredError` and says which plan opens it.

## Recipes

### Find a team

```python
for found in rugby.archive.search("bristol"):
    print(found["type"], found["id"], found["name"])
```

It finds competitions and players the same way. Ids never change, so you only look one up once.

### A league table

```python
seasons = rugby.competitions.seasons("cp_2HH5V21")              # the Premiership, newest first
season = next((s for s in seasons if s["current"]), seasons[0])  # the newest can be one that has not begun
table = rugby.seasons.standings(season["id"])
for row in table:
    print(row["pos"], row["team"]["name"], row["p"], row["w"], row["d"], row["l"], row["pd"], row["bp"], row["pts"])
```

### Lineups and the scoring timeline

```python
match = rugby.matches.get("mt_2J3WBQA", include=["lineups", "timeline"])
for p in match["lineups"]["home"]:
    print(p["shirt"], p["player"]["name"], p["position"], "(captain)" if p["captain"] else "")

for e in match["timeline"]:
    who = e["player"]["name"] if e["player"] else ""
    print(f"{e['minute']}'", e["type"], who, e["score"]["home"], e["score"]["away"])

rugby.matches.timeline("mt_2J3WBQA", type="try")                # only the tries
```

### Form and head to head

```python
print(rugby.teams.form("tm_2SF953S", last=10).meta["form"])     # "WLWLW..."

meetings = rugby.teams.head_to_head("tm_2SF953S", "tm_2GVM2JF")
print(meetings.meta["summary"])                                 # {"played": 27, "team_a_wins": 13, ...}
for m in meetings:
    print(m["date"], m["home"]["name"], m["home"]["score"], m["away"]["score"], m["away"]["name"])
```

### A player's career

```python
career = rugby.players.career("pl_0NCVEZ6")
print(career.meta["totals"]["apps"], "appearances,", career.meta["totals"]["tries"], "tries")

for s in rugby.players.seasons("pl_0NCVEZ6"):
    print(s["season"]["name"], s["competition"]["name"], s["apps"], s["tries"], s["points"])
```

### Top scorers of a season

```python
for row in rugby.stats.top_scorers("ss_2430VBG"):               # or match="mt_...", or team="tm_..." as well
    print(row["player"]["name"], row["team"]["name"], row["points"])
```

`try_scorers()` and `discipline()` work the same way, and all three also take a `competition` with `season_from` and `season_to`.

### Beyond the score

```python
stats = rugby.matches.stats("mt_2J3WBQA")                       # possession, tackles, carries, scrums and more
print(stats["home"]["team"]["name"], stats["home"]["possession_pct"], "% of the ball,", stats["home"]["tackles"], "tackles")

for row in rugby.stats.appearances(team="tm_2SF953S").items(max=10):
    print(row["player"]["name"], row["apps"], "matches since", row["first_match_date"])
```

### Late tries, debuts and bans

```python
# tries from the 78th minute that put a side ahead
late = rugby.matches.events(["try", "penalty_try"], competition="cp_2HH5V21", minute_from=78, took_lead=True)
for e in late.items(max=10):
    print(e["date"], e["minute"], e["team"]["name"], "v", e["opponent"]["name"], e["score"]["home"], e["score"]["away"])

for p in rugby.matches.milestones("mt_2WWKGM3"):
    if p["first_for_team"] or p["milestones"]:
        print(p["player"]["name"], p["team"]["name"], p["squads_for_team"], "times in the squad")

for p in rugby.players.list(level="age_grade", also_level="national", nationality="England", sort="first_test").items(max=10):
    print(p["player"]["name"], p["first_test_date"], "at", p["age_at_first_test"])

for s in rugby.players.suspensions(competition="cp_1ACRS3C").items(max=10):
    print(s["player"]["name"], s["offence"], s["length"], s["unit"])
```

### Analytics

```python
home = rugby.analytics.home_advantage(competition="cp_2HH5V21")
print(home["home_win_pct"], home["away_win_pct"], home["avg_home_margin"])
print(home.meta["basis"]["matches_counted"], "matches counted")

bench = rugby.analytics.bench(season="ss_3ZYFH1P")
for row in bench["teams"]:
    print(row["team"]["name"], row["replacement_points_per_match"])
```

Each one takes a team, a competition or a season. `meta["notes"]` says in plain words how the figures are worked out.

### Test ratings

```python
for row in rugby.teams.rankings()[:10]:
    print(row["rank"], row["team"]["name"], row["rating"])

rugby.teams.rankings("1999-11-06")                                            # as they stood after the 1999 World Cup final
```

These are the Rugby API's own ratings of the men's national sides, worked out from every Test since 1871.

### Results into pandas

```python
import pandas as pd

df = pd.json_normalize(list(rugby.seasons.matches("ss_2430VBG").items()))
df = df[df["status"] == "finished"]
(df["home.score"] - df["away.score"]).mean()
```

## Every endpoint

Each endpoint links to its own page in the documentation, with every parameter. **Live** also opens everything marked **Archive**.

### Matches

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `matches.list()` | [`GET /v1/matches`](https://rugbyapi.com/documentation/matches/list) | Every match in a range of dates, newest first, 50 a page | Free |
| `matches.get()` | [`GET /v1/matches/{id}`](https://rugbyapi.com/documentation/matches/get) | One match in full, with venue, referee, half time and how complete it is | Free |
| `matches.lineups()` | [`GET /v1/matches/{id}/lineups`](https://rugbyapi.com/documentation/matches/lineups) | Both matchday squads, with shirt, role, position and captain | Archive |
| `matches.timeline()` | [`GET /v1/matches/{id}/timeline`](https://rugbyapi.com/documentation/matches/timeline) | Every try, kick and card to the minute, with the player and the score after it | Archive |
| `matches.stats()` | [`GET /v1/matches/{id}/stats`](https://rugbyapi.com/documentation/matches/stats) | Possession, territory, tackles, carries, scrums and line-outs, for each side and player | Archive |
| `matches.availability()` | [`GET /v1/matches/{id}/availability`](https://rugbyapi.com/documentation/matches/availability) | Who is banned or listed injured for a match, by side | Archive |
| `matches.milestones()` | [`GET /v1/matches/{id}/milestones`](https://rugbyapi.com/documentation/matches/milestones) | Every player of both squads with his age, how often he has played for the side and what was a first or a landmark for him | Archive |
| `matches.events()` | [`GET /v1/events`](https://rugbyapi.com/documentation/matches/events) | Tries, kicks and cards across every match of a competition, a season, a team or a player, newest first, 50 a page | Archive |
| `matches.fixtures()` | [`GET /v1/fixtures`](https://rugbyapi.com/documentation/matches/fixtures) | Matches still to be played, nearest first | Free |
| `matches.results()` | [`GET /v1/results`](https://rugbyapi.com/documentation/matches/results) | Finished matches since a date, newest first | Free |
| `matches.today()` | [`GET /v1/matches/today`](https://rugbyapi.com/documentation/matches/today) | Today's matches in a time zone such as `Europe/London`, with the kickoff in local time | Live |
| `matches.live()` | [`GET /v1/matches/live`](https://rugbyapi.com/documentation/matches/live) | Matches being played now, with the score, the clock and every try, kick and card so far | Live |

### Competitions

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `competitions.list()` | [`GET /v1/competitions`](https://rugbyapi.com/documentation/competitions/list) | Every competition, with its seasons and how deep the data goes | Free |
| `competitions.seasons()` | [`GET /v1/competitions/{id}/seasons`](https://rugbyapi.com/documentation/competitions/seasons) | Every season of a competition, newest first | Free |

### Seasons

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `seasons.standings()` | [`GET /v1/seasons/{id}/standings`](https://rugbyapi.com/documentation/competitions/standings) | The league table, with bonus points | Free |
| `seasons.live_standings()` | [`GET /v1/seasons/{id}/standings/live`](https://rugbyapi.com/documentation/competitions/live-table) | The league table as it would stand if the matches in play ended now | Live |
| `seasons.matches()` | [`GET /v1/seasons/{id}/matches`](https://rugbyapi.com/documentation/competitions/season-matches) | Every fixture and result of a season, oldest first, 50 a page | Archive |
| `seasons.rounds()` | [`GET /v1/seasons/{id}/rounds`](https://rugbyapi.com/documentation/competitions/rounds) | A season's rounds in order, with the one being played now, and its pools | Free |
| `seasons.players()` | [`GET /v1/seasons/{id}/players`](https://rugbyapi.com/documentation/competitions/season-players) | Every player's figures for one season, not only the leaders | Archive |

### Teams

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `teams.get()` | [`GET /v1/teams/{id}`](https://rugbyapi.com/documentation/teams/get) | A team, with the competitions it has played in over the last year | Free |
| `teams.squad()` | [`GET /v1/teams/{id}/squad`](https://rugbyapi.com/documentation/teams/squad) | Every player a team lists now, with position and nationality | Archive |
| `teams.form()` | [`GET /v1/teams/{id}/form`](https://rugbyapi.com/documentation/teams/form) | A team's last results, 1 to 20 of them, and the run as one string in `meta["form"]` | Archive |
| `teams.matches()` | [`GET /v1/teams/{id}/matches`](https://rugbyapi.com/documentation/teams/matches) | A team's results and fixtures, newest first, 50 a page | Archive |
| `teams.head_to_head()` | [`GET /v1/head-to-head`](https://rugbyapi.com/documentation/teams/head-to-head) | Every meeting of two teams, newest first, with the record in `meta["summary"]` | Archive |
| `teams.rankings()` | [`GET /v1/rankings`](https://rugbyapi.com/documentation/teams/rankings) | The API's own ratings of the men's national sides, from every Test since 1871, now or on a date, and of clubs | Free |

### Players

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `players.get()` | [`GET /v1/players/{id}`](https://rugbyapi.com/documentation/players/get) | A player's profile, with position, team, height and weight where known | Archive |
| `players.list()` | [`GET /v1/players`](https://rugbyapi.com/documentation/players/search) | Players by birth date, nationality, position, side, competition or level, 50 a page | Archive |
| `players.seasons()` | [`GET /v1/players/{id}/seasons`](https://rugbyapi.com/documentation/players/seasons) | Appearances, starts, tries, kicks, cards and points by season | Archive |
| `players.career()` | [`GET /v1/players/{id}/career`](https://rugbyapi.com/documentation/players/career) | Totals for each competition, and for the whole career in `meta["totals"]` | Archive |
| `players.matches()` | [`GET /v1/players/{id}/matches`](https://rugbyapi.com/documentation/players/matches) | Every match a player was named in, newest first, with shirt, role and points | Archive |
| `players.sides()` | [`GET /v1/players/{id}/sides`](https://rugbyapi.com/documentation/players/sides) | Every club and national side a player has been named for, with the dates, oldest first | Archive |
| `players.suspensions()` | [`GET /v1/suspensions`](https://rugbyapi.com/documentation/stats/suspensions) | Who was banned, for how long and for what, newest match first, 50 a page | Archive |
| `players.injuries()` | [`GET /v1/injuries`](https://rugbyapi.com/documentation/stats/injuries) | Who is listed injured now in the NRL, with what and when he may be back | Archive |

### Referees

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `referees.get()` | [`GET /v1/referees/{id}`](https://rugbyapi.com/documentation/matches/referee) | A referee's matches in all and by competition, with home wins, close games, points, penalty goals and cards a match | Archive |
| `referees.matches()` | [`GET /v1/referees/{id}/matches`](https://rugbyapi.com/documentation/matches/referee-matches) | Every match a referee has taken or is named for, newest first, 50 a page | Archive |

### Leaders

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `stats.top_scorers()` | [`GET /v1/stats/top-scorers`](https://rugbyapi.com/documentation/stats/top-scorers) | Most points, with how they were scored | Archive |
| `stats.try_scorers()` | [`GET /v1/stats/try-scorers`](https://rugbyapi.com/documentation/stats/try-scorers) | Most tries | Archive |
| `stats.discipline()` | [`GET /v1/stats/discipline`](https://rugbyapi.com/documentation/stats/discipline) | Yellow and red cards by player | Archive |
| `stats.appearances()` | [`GET /v1/stats/appearances`](https://rugbyapi.com/documentation/stats/appearances) | The players named in the most matches for a team or a competition | Archive |

### Analytics

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `analytics.scoring_bands()` | [`GET /v1/analytics/scoring-bands`](https://rugbyapi.com/documentation/analytics/scoring-bands) | When points are scored and conceded, in ten-minute bands | Live |
| `analytics.game_state()` | [`GET /v1/analytics/game-state`](https://rugbyapi.com/documentation/analytics/game-state) | Half-time leads, comebacks, lead changes and close games | Live |
| `analytics.bonus_points()` | [`GET /v1/analytics/bonus-points`](https://rugbyapi.com/documentation/analytics/bonus-points) | How often sides earn the try bonus and the losing bonus | Live |
| `analytics.discipline()` | [`GET /v1/analytics/discipline`](https://rugbyapi.com/documentation/analytics/discipline) | Cards, and the points they cost while a player is off | Live |
| `analytics.goal_kicking()` | [`GET /v1/analytics/goal-kicking`](https://rugbyapi.com/documentation/analytics/goal-kicking) | Conversions landed out of tries scored, by team and by kicker | Live |
| `analytics.bench()` | [`GET /v1/analytics/bench`](https://rugbyapi.com/documentation/analytics/bench) | What replacements add in points, tries and cards | Live |
| `analytics.rotation()` | [`GET /v1/analytics/rotation`](https://rugbyapi.com/documentation/analytics/rotation) | Players used, changes to the starting side and usual pairings | Live |
| `analytics.home_advantage()` | [`GET /v1/analytics/home-advantage`](https://rugbyapi.com/documentation/analytics/home-advantage) | Home and away win rates and margins | Live |
| `analytics.totals()` | [`GET /v1/analytics/totals`](https://rugbyapi.com/documentation/analytics/totals) | Total points and winning margins: averages and how they spread | Live |
| `analytics.referees()` | [`GET /v1/analytics/referees`](https://rugbyapi.com/documentation/analytics/referees) | Each referee beside the average, for points, cards and close games | Live |
| `analytics.weather()` | [`GET /v1/analytics/weather`](https://rugbyapi.com/documentation/analytics/weather) | Results by rain, wind and temperature at kickoff | Live |
| `analytics.rest_travel()` | [`GET /v1/analytics/rest-travel`](https://rugbyapi.com/documentation/analytics/rest-travel) | Days of rest and distance from home, beside results | Live |
| `analytics.first_try()` | [`GET /v1/analytics/first-try`](https://rugbyapi.com/documentation/analytics/first-try) | Who scores the first try and when, and how often that side wins | Live |
| `analytics.crowds()` | [`GET /v1/analytics/crowds`](https://rugbyapi.com/documentation/analytics/crowds) | Attendance by team, ground and season | Live |

### Search and status

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `archive.search()` | [`GET /v1/search`](https://rugbyapi.com/documentation/platform/search) | Competitions, teams and players by at least 2 letters of a name, with their ids | Free |
| `archive.status()` | [`GET /v1/status`](https://rugbyapi.com/documentation/platform/status) | When the archive was last updated, and its newest result | Free |
| `archive.changes()` | [`GET /v1/changes`](https://rugbyapi.com/documentation/matches/changes) | What has changed since a moment, oldest first | Archive |
| `archive.coverage()` | [`GET /v1/coverage`](https://rugbyapi.com/documentation/competitions/coverage) | How many matches and results are held, and how many carry each kind of detail, 50 rows a page | Free |
| `archive.codes()` | [`GET /v1/codes`](https://rugbyapi.com/documentation/competitions/codes) | What is held of rugby union, sevens and rugby league | Free |

### Your key

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://rugbyapi.com/documentation/platform/usage) | The plan, lookups used today and what is left | Free |
| `account.faq()` | [`GET /v1/faq`](https://rugbyapi.com/documentation/platform/faq) | Answers about keys, plans, limits, errors and the data, found by a question in plain words | Free |

## Paging

`matches.list()` and `seasons.matches()` come 50 at a time. `items()` walks every page, fetching as it goes:

```python
for m in rugby.matches.list("2026-10-01", "2026-12-20", team="tm_2SF953S").items():
    ...
for m in rugby.seasons.matches("ss_2430VBG").items(max=60):     # the first 60
    ...
for page in rugby.seasons.matches("ss_2430VBG").pages():
    print(page.meta["page"], "of", page.meta["pages"])
```

Each page is one lookup. Every other list comes whole, so you can loop over the answer itself.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from rugbyapi import AsyncClient

async def main():
    async with AsyncClient() as rugby:
        a, b = await asyncio.gather(rugby.teams.get("tm_2SF953S"), rugby.teams.get("tm_2GVM2JF"))
        print(a["name"], b["name"])
        season = await rugby.seasons.matches("ss_2430VBG")
        async for m in season.items():
            print(m["date"], m["home"]["name"], m["away"]["name"])

asyncio.run(main())
```

## Errors

Every error extends `RugbyAPIError`. Those the API sends also carry `status` and `code`. The code never changes, so it is safe to test for.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, one the API does not know, or one that was replaced |
| `PlanRequiredError` | The endpoint or the dates are on a bigger plan, which `plan` names |
| `NotFoundError` | Nothing has that id |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Today's lookups are used; `resets_utc` says when they start again |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from rugbyapi import NotFoundError, PlanRequiredError

try:
    match = rugby.matches.get("mt_2J3WBQA")
except NotFoundError:
    print("No such match")
except PlanRequiredError as e:
    print(e, e.plan)
```

The API's own list is on the [errors page](https://rugbyapi.com/documentation/guides/errors).

## Limits and retries

- Plans have a number of lookups a day, starting again at 00:00 UTC.
- Only an answer with data counts. A mistyped id, a refused call and `account.usage()` cost nothing.
- Server errors and lost connections are tried twice more, with a growing wait. Everything else is raised at once.
- `rugby.last_rate_limit` holds the limits from the last answer.

More is on the [rate limits page](https://rugbyapi.com/documentation/guides/rate-limits).

## Settings

```python
Client(
    api_key=None,          # or RUGBY_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `rugby.get("/v1/teams/{id}/squad", {"id": "tm_2SF953S"})`.

## Questions

**Is there a free rugby API?** Yes. A [free key](https://rugbyapi.com/documentation/free-key) reads yesterday's results, today's matches, every fixture ahead, current league tables, teams and Test ratings, with no card.

**Does it cover rugby league and sevens?** Yes. The NRL, Super League and SVNS are all here, and `rugby.archive.search("nrl")` finds their ids. The scoring detail is deepest in union.

**Does it have the Six Nations and the World Cup?** Yes, both for men and women, with lineups and scoring timelines for most matches.

**How far back do results go?** To the first Test in 1871. Lineups and timelines are mostly on recent seasons.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://rugbyapi.com/documentation/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://rugbyapi.com/support). For this client, open an [issue](https://github.com/RugbyAPI/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://rugbyapi.com/terms).
