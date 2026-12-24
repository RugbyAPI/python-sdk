"""One match: the score, how it was scored, and both starting sides. Needs the Archive plan.

Run: RUGBY_API_KEY=... python examples/match_report.py mt_2J3WBQA
"""

import sys

from rugbyapi import Client, PlanRequiredError

match_id = sys.argv[1] if len(sys.argv) > 1 else "mt_2J3WBQA"
with Client() as rugby:
    try:
        m = rugby.matches.get(match_id, include=["lineups", "timeline"])
    except PlanRequiredError as e:
        sys.exit(str(e))
    home, away = m["home"], m["away"]
    print(f"{home['name']} {home['score']} - {away['score']} {away['name']}")
    print(f"{m['competition']['name']} {m['season']['name']}, {m['date']}\n")
    for e in m["timeline"]:
        who = e["player"]["name"] if e["player"] else ""
        side = home["name"] if e["side"] == "home" else away["name"]
        print(f"{e['minute'] or '':>3}'  {e['score']['home']!s:>2} - {e['score']['away']!s:<2}  {e['type'].replace('_', ' '):<13} {who} ({side})")
    print()
    for a, b in zip(m["lineups"]["home"][:15], m["lineups"]["away"][:15]):
        print(f"{a['player']['name'] or '?':>26} {a['shirt']!s:>3}   {b['shirt']!s:<3} {b['player']['name']}")
