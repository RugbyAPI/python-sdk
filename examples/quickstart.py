"""The latest rugby results and the next week's fixtures. Works on the free key.

Run: RUGBY_API_KEY=... python examples/quickstart.py
"""

from rugbyapi import Client

with Client() as rugby:
    print("Results")
    for m in rugby.matches.results():
        print(f"  {m['date']}  {m['home']['name'] or '?':>24} {m['home']['score']!s:>3} - {m['away']['score']!s:<3} {m['away']['name'] or '?':<24} {m['competition']['name']}")
    print("\nFixtures")
    for m in rugby.matches.fixtures(days=7):
        print(f"  {m['date']}  {m['home']['name'] or '?':>24}  v  {m['away']['name'] or '?':<26} {m['competition']['name']}")
