"""The current league table of a competition. Works on the free key.

Run: RUGBY_API_KEY=... python examples/league_table.py premiership
"""

import sys

from rugbyapi import Client


def n(value: object) -> object:
    return "" if value is None else value          # a figure that is not known is left blank


name = sys.argv[1] if len(sys.argv) > 1 else "premiership"
with Client() as rugby:
    found = [f for f in rugby.archive.search(name) if f["type"] == "competition"]
    if not found:
        sys.exit(f"No competition found for {name}")
    # The one with exactly that name, or the first.
    competition = next((f for f in found if f["name"].lower() == name.lower()), found[0])
    seasons = rugby.competitions.seasons(competition["id"])
    season = next((s for s in seasons if s["current"]), seasons[0])
    table = rugby.seasons.standings(season["id"])
    print(f"{competition['name']} {season['name']}\n\n      {'':<26} P   W   D   L    PD  BP  Pts")
    for r in table:
        print(f"{n(r['pos']):>4}  {r['team']['name'] or '?':<24} {n(r['p']):>3} {n(r['w']):>3} {n(r['d']):>3} {n(r['l']):>3} {n(r['pd']):>5} {n(r['bp']):>3} {n(r['pts']):>4}")
