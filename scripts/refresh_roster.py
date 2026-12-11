"""Refresh the cached Data Dragon roster. Explicit command only.

Fetches the current patch champion list from Riot Data Dragon (free,
public, no key) and caches it in data/ddragon_champion.json with its
source and version, then re-exports the web UI data.
Run: python scripts/refresh_roster.py
"""

import datetime
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

VERSIONS = "https://ddragon.leagueoflegends.com/api/versions.json"
CACHE = os.path.join(os.path.dirname(__file__), "..", "data",
                     "ddragon_champion.json")


def main():
    with urllib.request.urlopen(VERSIONS, timeout=15) as r:
        version = json.load(r)[0]
    url = (f"https://ddragon.leagueoflegends.com/cdn/{version}"
           f"/data/en_US/champion.json")
    with urllib.request.urlopen(url, timeout=20) as r:
        payload = json.load(r)
    cache = {"source": "Riot Data Dragon", "version": version,
             "url": url, "fetched": datetime.date.today().isoformat(),
             "data": payload["data"]}
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, "w") as fh:
        json.dump(cache, fh, indent=1)
    print(f"cached {len(payload['data'])} champions, patch {version}")
    from export_app_data import main as export
    export()


if __name__ == "__main__":
    main()
