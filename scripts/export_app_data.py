"""Export the champion pool for the static web UI.

Writes app/champions.js (a script tag payload, so the UI works from
file:// with no fetch) and app/champions.json (same data for tooling).
Run after any pool change: python scripts/export_app_data.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fearless.champions import POOL
from fearless.roster import load_full_pool

APP_DIR = os.path.join(os.path.dirname(__file__), "..", "app")


def champion_rows(pool=None):
    pool = pool or load_full_pool()
    rows = []
    for champ in sorted(pool.values(), key=lambda c: c.name):
        rows.append({
            "name": champ.name,
            "roles": list(champ.roles),
            "tags": sorted(champ.tags),
            "power": champ.power,
            "curated": champ.name in POOL,
        })
    return rows


def main():
    rows = champion_rows()
    os.makedirs(APP_DIR, exist_ok=True)
    with open(os.path.join(APP_DIR, "champions.json"), "w") as fh:
        json.dump(rows, fh, indent=1)
    with open(os.path.join(APP_DIR, "champions.js"), "w") as fh:
        fh.write("window.CHAMPIONS = ")
        json.dump(rows, fh)
        fh.write(";\n")
    print(f"exported {len(rows)} champions to app/")


if __name__ == "__main__":
    main()
