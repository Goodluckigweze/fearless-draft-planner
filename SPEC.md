# Sky's The Limit: Fearless Draft Series Planner

Category 2, League of Legends macro scouting and draft management.
Cloud9 x JetBrains, Devpost. Deadline 12 January 2027, 20:00 WAT.
Category winner $6,000, runner up $2,000, plus a $1,000 bonus for Best
AI-Powered Workflow Story across categories.

## The problem

Fearless Draft changed pro League. In a series, any champion picked in an
earlier game is unavailable to both teams for the rest of the series.
By game 4 or 5 of a best of 5, forty champions are locked and coaches
are drafting from the bottom of the pool under time pressure.

Most draft tools plan one game. The series is where Fearless is won:
spending a scarce role early, or saving it, decides game 5 before it
starts. This tool plans the whole series.

## What it does

1. Series state. Best of 1, 3 or 5. Picks, bans and Fearless locks
   enforced by the engine. Illegal drafts are refused with the reason.
2. Pool depth by role. What is left for each role in game N, with
   warnings when a role cannot cover the games remaining.
3. Pick recommendations with reasoning. Patch power, composition fit,
   counter value against the enemy draft, flex value, and a Fearless
   spend cost that prices saving scarce champions for later games.
4. Ban recommendations with reasoning. Strength, synergy with their
   picks, flex threat. Locked champions are never suggested.
5. One screen series plan a coach reads between games.

## Judging criteria, scored against our build

Stage 1 is pass or fail: viability plus genuine JetBrains tool use.
Stage 2 is five equally weighted criteria.

Technological Implementation. A tested rules engine, not a mockup.
Fearless legality, spend cost model, composition and counter scoring,
161 tests green, covering the engine, the full roster pool and the
web UI data export. The browser board ports the same engine and
scoring weights to JavaScript.

Design. One screen between games: locked count, depth by role,
warnings, top picks and bans with reasons. Built for a coach with
ninety seconds, not for a data analyst with an afternoon.

Potential Impact. Every pro league running Fearless has this exact
problem weekly. The tool is series native where existing tools are
game native.

Quality of the Idea. The spend cost is the idea: pricing a pick by
what it costs the rest of the series, in plain words a coach can
argue with.

Presentation. Demo video under 3 minutes: draft games 1 and 2, watch
the pool shrink, read the game 3 plan, show a spend warning firing.
Five minute judge verification in the README.

## JetBrains tool use, stated honestly

The build runs through PyCharm. The repository carries a committed
.idea project (Python 3.12 module, run and test configuration) and
.junie guidelines for the Junie coding agent, as the rules encourage.

Honest status: the core engine, the full roster data layer and the
browser draft board were written and tested in a plain Python and
JavaScript environment. Junie did not generate any of this code, and
we do not claim otherwise. The PyCharm project files and Junie
guidelines are committed ready to open. The JetBrains codes issued
at registration (All Products Pack plus AI Ultimate, two months)
were redeemed on 11 December 2026, All Products Pack first because
AI Ultimate needs an IDE licence to activate, and the licence
agreement was signed the same day. Junie CLI 26.12.1 was installed
from the official JetBrains installer that evening. Its first
build session ran on 11 December 2026, authenticated against the
entrant's JetBrains account, on the bounded task prepared in
JUNIE_SESSION.md. Junie produced the series plan export in
fearless/export.py, covering locked champions, pool depth by role
with dry and thin warnings, and the top three pick and ban
suggestions with reasons, plus tests in tests/test_export.py, the
package export in fearless/__init__.py and README usage notes.
The suite went from 18 tests before the session to 25 after, all
passing, and demo.py still runs. Engine legality rules and
scoring weights were not changed. From that session onward,
development runs with Junie under the committed guidelines, and
this section names exactly what Junie produced, with dates. A second
Junie session on 11 December 2026 added JSON series save and load
(fearless/persistence.py) with validation on load and 16 tests,
taking the suite from 25 to 41 passing. A third Junie session the same day added pool depth visualisation data (fearless/depth.py) with 11 tests, taking the suite to 52 passing. A fourth Junie session the same day added explainable pick breakdowns (fearless/explain.py) with 12 tests, taking the suite to 64 passing.  A fifth Junie session the same day added validated champion data profiles for all 173 champions in fearless/profiles.py, joined from the cached Data Dragon file only (class tags, info ratings, partype, base stats and growth, with derived damage type, range class and scaling label documented as heuristics, not pro stats), plus tests in tests/test_profiles.py, taking the suite to 107 passing.  A sixth Junie session the same day added a counter and synergy data layer in fearless/matchups.py, derived transparently from draft tags and Data Dragon profile fields with plain word reasons, labelled in code as a heuristic and not pro match statistics or GRID data, plus tests in tests/test_matchups.py, taking the suite to 135 passing.  A seventh Junie session the same day added series analytics in fearless/analytics.py, a deterministic pool exhaustion forecast by role across the remaining games with worst case and expected case, thin and dry game numbers, plain word warnings and stated assumptions, plus a heuristic damage and range balance forecast from the champion profiles, with tests in tests/test_analytics.py, taking the suite to 158 passing.  An eighth Junie session the same day added browser board data wiring: profile fields (damage type, range class, scaling, class tags) exported for all 173 champions into app/champions.js and app/champions.json and shown on the board, browser series save and load with localStorage and JSON export and import validated against Fearless rules, and a next game depth forecast line per role, with tests in tests/test_app_export.py and Node syntax and DOM simulation checks (no headless browser visual check), taking the suite to 161 passing. That
sequence is what makes Stage 1 pass truthfully.

## Data sources, free and public only

Riot Data Dragon, official and free with no key, for the full champion
roster per patch. Done: 173 champions cached in data/ at patch
16.24.1 with source and fetch date recorded. Roles are curated
locally for every champion because Data Dragon does not publish
them. Seed champions keep hand set tags and power; the rest carry
class derived tags and a neutral power prior.

GRID esports data, provided free to entrants and optional for this
category, for pro pick and ban rates to replace hand set power priors
if access lands.

Coach entered priors. Power values are editable, so a team encodes its
own scouting with no external feed. The engine runs fully offline on
the seed pool, so judging never depends on a network call.

No money is spent anywhere in this build.

## Roadmap to submission

Done: engine, recommendations, series plan, demo, 161 tests, PyCharm
and Junie project files, full 173 champion roster from Data Dragon,
browser draft board in app/ with pick and ban actions for both
teams, role depth panel, warnings, recommendations with reasons,
and game advance that locks picks for both teams.

Done since: three further Junie sessions on 11 December 2026
(save and load, pool depth data, explainable breakdowns, 161 tests
passing), public repo with live GitHub Pages board, screen capture
demo video under 3 minutes with voiceover and captions, and a
Devpost entry draft in DEVPOST_DRAFT.md.

Next: entrant uploads the demo video, adds the video link to the
Devpost draft, and submits before 12 January 2027, 20:00 WAT. GRID
priors locally if used and never committed.
