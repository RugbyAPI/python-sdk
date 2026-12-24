"""How much playing at home is worth in a competition, team by team. Needs the Live plan.

Run: RUGBY_API_KEY=... python examples/home_advantage.py cp_2HH5V21
"""

import sys

from rugbyapi import Client, PlanRequiredError

competition = sys.argv[1] if len(sys.argv) > 1 else "cp_2HH5V21"
with Client() as rugby:
    try:
        found = rugby.analytics.home_advantage(competition=competition)
    except PlanRequiredError as e:
        sys.exit(str(e))
    print(f"{found.meta['scope']['competition']['name']}, {found['matches']} matches")
    print(f"Home sides win {found['home_win_pct']}%, by {found['avg_home_margin']} points on average\n")
    for t in found["teams"][:12]:
        print(f"{t['team']['name'] or '?':<24} home {t['home_win_pct']!s:>5}%   away {t['away_win_pct']!s:>5}%")
