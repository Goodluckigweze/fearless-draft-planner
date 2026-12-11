"""Data source plan, implemented as a loader stub with a clear contract.

Free and public sources only, no keys, no money:
1. Riot Data Dragon (ddragon.leagueoflegends.com): official champion
   list, roles are not included, so roles and tags stay curated locally.
   Used to grow the pool from the seed set to the full roster and to
   refresh champion names each patch.
2. GRID esports data: provided free to entrants by the organisers,
   optional for Category 2. Used, if access lands, for pro pick and ban
   rates per patch to replace the hand set power priors.
3. Coach entered priors: power values are editable in champions.py, so a
   team can encode its own scouting without any external feed.

This module never runs at import time and the engine works fully offline
on the seed pool, so judging never depends on a network call.
"""

import json
import urllib.request

DDRAGON_VERSIONS = "https://ddragon.leagueoflegends.com/api/versions.json"


def fetch_champion_names():
    """Return the current Data Dragon champion name list. Network call,
    only ever invoked explicitly from the CLI refresh command."""
    with urllib.request.urlopen(DDRAGON_VERSIONS, timeout=10) as r:
        version = json.load(r)[0]
    url = (f"https://ddragon.leagueoflegends.com/cdn/{version}"
           f"/data/en_US/champion.json")
    with urllib.request.urlopen(url, timeout=10) as r:
        data = json.load(r)["data"]
    return sorted(v["name"] for v in data.values())
