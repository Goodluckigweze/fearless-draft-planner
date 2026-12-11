# Data sources

ddragon_champion.json is a cache of Riot Data Dragon, the official
free champion data service, no key required. It carries champion
names and class tags for the patch recorded inside the file, plus the
exact source URL and fetch date. Refresh it with
`python scripts/refresh_roster.py`.

Lane roles are not published by Data Dragon. Roles for the 48 seed
champions and for the rest of the roster are curated locally in
fearless/champions.py and fearless/roster.py. Power priors for seed
champions are hand set; the rest carry a neutral 0.57 prior for a
coach to edit.

No GRID data is stored in this repository. GRID starter data is
licensed for hackathon project use during the hackathon only, so it
is never committed here.
