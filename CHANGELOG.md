# Changelog

All notable changes to `rugbyapi` are listed here. Versions follow [Semantic Versioning](https://semver.org).

## 1.0.0

The first release, with 41 endpoints of the [Rugby API](https://rugbyapi.com).

- `Client` and `AsyncClient`, with the same resources and calls.
- `items()` and `pages()` follow every page.
- Retries for server errors and lost connections. A spent day is never retried.
- One exception for each kind of error, with the API's code and message.
- Fully typed. One dependency, httpx.
