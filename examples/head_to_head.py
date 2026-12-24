"""Two teams' record against each other, and the form of both. Needs the Archive plan.

Run: RUGBY_API_KEY=... python examples/head_to_head.py bristol harlequins
"""

import sys

from rugbyapi import Client, PlanRequiredError


def find(rugby: Client, name: str) -> dict:
    team = next((f for f in rugby.archive.search(name) if f["type"] == "team"), None)
    return team or sys.exit(f"No team found for {name}")


names = sys.argv[1:3] if len(sys.argv) > 2 else ["bristol", "harlequins"]
with Client() as rugby:
    a, b = (find(rugby, n) for n in names)
    try:
        meetings = rugby.teams.head_to_head(a["id"], b["id"])
    except PlanRequiredError as e:
        sys.exit(str(e))
    s = meetings.meta["summary"]
    print(f"{a['name']} {s['team_a_wins']} - {s['team_b_wins']} {b['name']}, {s['draws']} drawn\n")
    for m in meetings[:10]:
        print(f"{m['date']}  {m['home']['name'] or '?':>22} {m['home']['score']!s:>3} - {m['away']['score']!s:<3} {m['away']['name']}")
    print()
    for t in (a, b):
        print(f"{t['name']:>22}  {rugby.teams.form(t['id'], last=10).meta['form']}")
