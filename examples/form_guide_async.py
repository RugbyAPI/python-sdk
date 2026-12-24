"""The form of several teams, read at the same time. Needs the Archive plan.

Run: RUGBY_API_KEY=... python examples/form_guide_async.py bristol harlequins saracens
"""

import asyncio
import sys

from rugbyapi import AsyncClient, PlanRequiredError

names = sys.argv[1:] or ["bristol", "harlequins", "saracens"]


async def main() -> None:
    async with AsyncClient() as rugby:
        async def read(name: str) -> str:
            found = [f for f in await rugby.archive.search(name) if f["type"] == "team"]
            if not found:
                return f"{name:>24}  not found"
            form = await rugby.teams.form(found[0]["id"], last=10)
            return f"{found[0]['name'] or name:>24}  {form.meta['form']}"

        for line in await asyncio.gather(*(read(n) for n in names)):
            print(line)


try:
    asyncio.run(main())
except PlanRequiredError as e:
    sys.exit(str(e))
