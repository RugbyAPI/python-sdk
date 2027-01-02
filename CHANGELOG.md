# Changelog

All notable changes to `rugbyapi` are listed here. Versions follow [Semantic Versioning](https://semver.org).

## 1.2.0

- Fourteen new calls: who is out for a match, debuts and milestones, tries, kicks and cards across many matches, the league table as it stands during play, players by age, country and level, the sides a player has played for, suspensions, injuries, a referee's record and matches, what has changed since a moment, what is held, the games covered, and the answers of the site's FAQ.
- New choices: days in a time zone, only matches with a complete timeline or line-ups, rugby union, sevens or league, men or women, and age grades. Ratings of clubs as well as national sides. A player's and a team's matches now go on past the first page.

## 1.1.1

- README: the league table is that of the season being played. The newest one in the list can be a season that has not begun, and that has no table yet.

## 1.1.0

- Five new calls: match figures beyond the score, live matches, the rounds of a season, every player of a season, and the most appearances.
- Leaders over several seasons of a competition, and a season's matches by round, stage or pool.
- `include` adds venue, half time, context or quality to lists of matches.

## 1.0.0

The first release, with 41 endpoints of the [Rugby API](https://rugbyapi.com).

- `Client` and `AsyncClient`, with the same resources and calls.
- `items()` and `pages()` follow every page.
- Retries for server errors and lost connections. A spent day is never retried.
- One exception for each kind of error, with the API's code and message.
- Fully typed. One dependency, httpx.
