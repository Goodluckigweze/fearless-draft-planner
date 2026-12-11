# Fearless Draft Series Planner

A League of Legends draft planner built for Fearless Draft series,
where any champion picked in an earlier game is unavailable to both
teams for the rest of the series. It tracks the shrinking pool by
role, warns when a role runs dry, and recommends picks and bans with
plain reasoning, including what a pick costs the rest of the series.

Built for the Cloud9 x JetBrains Sky's The Limit Hackathon, Category 2,
League of Legends macro scouting and draft management.

## Try the draft board

Open `app/index.html` in any browser. No build step and no network
needed: it works from a local file and on GitHub Pages as is.

Choose best of 1, 3 or 5. Act as blue or red, pick or ban by clicking
champion tiles, search and filter by role, then press Finish game to
lock both teams picks for the rest of the series. The side panel
shows pool depth by role with warnings, plus top pick and ban
suggestions with their reasons, updated after every action. Illegal
moves are refused with the reason, for example picking a champion
that is fearless locked.

## Five minute judge verification

1. Clone the repo and open it in PyCharm. The committed .idea project
   loads as a Python 3.12 module.
2. Run the tests: `python -m pytest tests/ -q`. One hundred and seven tests cover
   Fearless locking for both teams, bans not carrying over, duplicate
   refusal, spend cost rising as depth falls, recommendation
   legality, the full roster pool, and the web UI data export.
3. Run the demo: `python demo.py`. It drafts games 1 and 2 of a best
   of 5 on the seed pool, then prints the game 3 plan: 20 champions
   Fearless locked, pool depth by role, and top pick and ban
   suggestions with reasons.
4. Open `app/index.html`, draft a game, finish it, and try to pick a
   game 1 champion in game 2. The board refuses, naming the
   Fearless lock.
5. Read SPEC.md for the judging criteria mapping and the honest
   JetBrains tooling statement.

No dependencies beyond Python 3.12 and pytest for the engine. The web
board is plain HTML, CSS and JavaScript with the champion data in
`app/champions.js`, generated from the Python pool by
`scripts/export_app_data.py`.

To share a plain-text plan for either side from Python:

```python
from fearless import Series, export_series_plan

series = Series(best_of=5)
print(export_series_plan(series, side="blue"))
```

The export includes current picks and bans, Fearless locks, available
role depth and warnings, and up to three reasoned picks and bans.

A series can be saved mid draft and loaded later, with Fearless locks
intact. Loading replays every draft through the engine rules, so a
tampered file that re-picks a locked champion is refused:

```python
from fearless import save_series, load_series

save_series(series, "series.json")
series = load_series("series.json")
```

## How recommendations work

Score combines patch power prior, composition fit (tags the draft
still lacks), counter value against the enemy draft, flex value, and
a Fearless spend cost that rises as a role pool thins. Every
suggestion returns its reasons, so a coach can argue with it. The
JavaScript board ports the Python engine and recommender with the
same rules and the same scoring weights.

## Data

Full roster of 173 champions. Names and class tags come from Riot
Data Dragon, official and free with no key, cached in
`data/ddragon_champion.json` with its patch, source URL and fetch
date recorded inside. Refresh with `python scripts/refresh_roster.py`.
Data Dragon does not publish lane roles, so roles are curated locally
for every champion. The 48 seed champions carry hand set tags and
power priors; the rest carry tags derived from their Data Dragon
class and a neutral power prior of 0.57 for a coach to edit. See
`data/SOURCE.md` and `fearless/roster.py`.

No GRID data is stored in this repository. GRID starter data is
licensed for hackathon project use during the hackathon only, so it
is never committed here. If GRID priors are used for a demo, they
stay local and out of the repo.

## JetBrains tools

The repository carries a committed .idea PyCharm project and
`.junie/guidelines.md` for the Junie coding agent. The JetBrains
codes issued at registration (All Products Pack plus AI Ultimate)
were redeemed on 11 December 2026 and the licence agreement signed
the same day. Junie CLI 26.12.1 was installed from the official
JetBrains installer on 11 December 2026. Its first build session
ran that evening, authenticated against the entrant's JetBrains
account, on the bounded task in JUNIE_SESSION.md. Junie produced
the series plan export in fearless/export.py, its tests in
tests/test_export.py, the package export in fearless/__init__.py
and the usage notes above. The suite went from 18 tests before the
session to 25 after, all passing, and demo.py still runs. Engine
legality rules and scoring weights were not changed. SPEC.md
states what was built where, with no claim beyond what actually
happened. A second Junie session on 11 December 2026 added series
save and load in fearless/persistence.py with tests in
tests/test_persistence.py, taking the suite from 25 tests to 41. A third Junie session the same day added pool depth visualisation data in fearless/depth.py with tests in tests/test_depth.py, taking the suite from 41 tests to 52. A fourth Junie session the same day added explainable pick breakdowns in fearless/explain.py with tests in tests/test_explain.py, taking the suite from 52 tests to 64, with scoring verified unchanged against the previous scorer. A fifth Junie session the same day added validated champion data profiles for all 173 champions in fearless/profiles.py, joined from the cached Data Dragon file only (class tags, info ratings, partype, base stats and growth, with derived damage type, range class and scaling label documented as heuristics, not pro stats), plus tests in tests/test_profiles.py, taking the suite from 64 tests to 107. A sixth Junie session the same day added a counter and synergy data layer in fearless/matchups.py, derived transparently from draft tags and Data Dragon profile fields with plain word reasons, labelled in code as a heuristic and not pro match statistics or GRID data, plus tests in tests/test_matchups.py, taking the suite from 107 tests to 135. A seventh Junie session the same day added series analytics in fearless/analytics.py, a deterministic pool exhaustion forecast by role across the remaining games with worst case and expected case, thin and dry game numbers, plain word warnings and stated assumptions, plus a heuristic damage and range balance forecast from the champion profiles, with tests in tests/test_analytics.py, taking the suite from 135 tests to 158. An eighth Junie session the same day added browser board data wiring: profile fields (damage type, range class, scaling, class tags) exported for all 173 champions into app/champions.js and app/champions.json and shown on the board, browser series save and load with localStorage and JSON export and import validated against Fearless rules, and a next game depth forecast line per role, with tests in tests/test_app_export.py and Node syntax and DOM simulation checks (no headless browser visual check), taking the suite from 158 tests to 161.

## License

MIT.
