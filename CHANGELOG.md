# Changelog

All notable changes to `rugbyapi` are listed here. Versions follow [Semantic Versioning](https://semver.org).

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
