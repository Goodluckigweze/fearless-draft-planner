# Devpost entry draft, not submitted

Hackathon: Cloud9 x JetBrains Sky's The Limit.
Category: Category 2, League of Legends macro scouting and draft
management.
Deadline: 12 January 2027, 20:00 WAT.
Status: draft prepared 11 December 2026. Nothing submitted yet.

## Project name

Fearless Draft Series Planner

## Tagline

Plan the whole Fearless series, not one game. See the pool shrink,
price every pick by what it costs later games, and read
recommendations that argue their case.

## Links

Live board: https://goodluckigweze.github.io/fearless-draft-planner/

Public repo: https://github.com/Goodluckigweze/fearless-draft-planner

Demo video: to be added after upload by the entrant. The video file
and YouTube title and description pack are prepared locally.

## Inspiration

Fearless Draft changed pro League of Legends. Any champion picked in
an earlier game is unavailable to both teams for the rest of the
series. By game five of a best of five, fifty champions can be
locked out. Most draft tools plan one game. Coaches lose series in
game two by spending a scarce role they needed in game five. This
tool plans the whole series.

## What it does

Choose best of 1, 3 or 5, act as blue or red, and pick or ban by
clicking champion tiles from the full 173 champion roster. Search
and filter by role. Press Finish game and both teams picks become
Fearless locked for the rest of the series, while bans do not carry
over. Illegal moves are refused with the reason named.

Every champion tile carries a data profile: damage type, range
class and scaling label, derived from Riot Data Dragon ratings,
base attack range and stat growth, and labelled on the board as
rough estimates, not actual damage or ability scaling. The side
panel shows pool depth by role with dry and thin warnings and a
next game depth forecast line per role, plus top pick and ban
suggestions with reasons, updated after every action. The series
saves and loads in the browser, with JSON export and import
validated against the Fearless rules, so a tampered save that
re-picks a locked champion is refused with the reason named.

The Python engine also exports a plain text series plan a coach can
paste into chat, saves and loads a series mid draft with
validation, returns pool depth visualisation data, explains any
pick with a full score breakdown, holds validated champion data
profiles for all 173 champions, scores counters and synergies
from draft tags and profile fields with plain word reasons, and
forecasts pool exhaustion by role across the remaining games with
worst case and expected case, thin and dry game numbers, plain
word warnings and stated assumptions. The counter, synergy,
scaling and forecast layers are labelled heuristics from Data
Dragon tags and profiles, not pro match statistics.

## How we built it, tool by tool, stated honestly

The core Fearless engine, the full roster data layer and the browser
draft board were written and tested first in a plain Python and
JavaScript environment. Junie did not generate that code, and we do
not claim otherwise. The repo carries a committed .idea PyCharm
project and .junie guidelines for the Junie coding agent.

The JetBrains codes issued at registration, All Products Pack plus
AI Ultimate, were redeemed on 11 December 2026 and the licence
agreement signed the same day. Junie CLI 26.12.1 was installed from
the official JetBrains installer that evening, authenticated
against the entrant JetBrains account.

Eight dated Junie sessions then ran on 11 December 2026, each a
bounded task under the committed guidelines, each committed with
Junie and the date in the commit message:

1. Series plan export, fearless/export.py, with tests. The suite
   went from 18 tests to 25.
2. Series save and load with validation, fearless/persistence.py,
   with tests. The suite went from 25 tests to 41.
3. Pool depth visualisation data, fearless/depth.py, with tests.
   The suite went from 41 tests to 52.
4. Explainable pick breakdowns, fearless/explain.py, with tests,
   and a scorer refactor verified unchanged by 600 recommendation
   comparisons against the previous scorer. The suite went from
   52 tests to 64.
5. Champion data profiles, fearless/profiles.py: a validated
   profile for all 173 champions joined from the cached Data
   Dragon file only, with derived damage type, range class and
   scaling label documented as heuristics, with tests. The suite
   went from 64 tests to 107.
6. Counter and synergy data layer, fearless/matchups.py, derived
   transparently from draft tags and Data Dragon profile fields
   with plain word reasons, labelled in code as a heuristic and
   not pro match statistics or GRID data, with tests. The suite
   went from 107 tests to 135.
7. Series pool exhaustion forecast, fearless/analytics.py: a
   deterministic forecast by role across the remaining games with
   worst case and expected case, thin and dry game numbers, plain
   word warnings, stated assumptions and a heuristic damage and
   range balance forecast, with tests. The suite went from
   135 tests to 158.
8. Browser board data wiring: profile fields exported for all
   173 champions into app/champions.js and app/champions.json and
   shown on the board tiles, browser series save and load with
   localStorage and JSON export and import validated against the
   Fearless rules, and a next game depth forecast line per role,
   with tests. The suite went from 158 tests to 161.

Engine legality rules and scoring weights were not changed by any
Junie session. JUNIE_SESSION.md in the repo records each session
and exactly what it produced. PyCharm itself was not run headless
on the build machine, so no PyCharm generated code is claimed. The
.idea project is committed ready to open in PyCharm for judging.

Champion names and class tags come from Riot Data Dragon, official
and free with no key, cached in the repo with patch, source and
fetch date. Roles are curated locally because Data Dragon does not
publish lane roles. No GRID data is stored in the repo or claimed
in the demo. GRID starter data is licensed for hackathon use
during the hackathon only, so it is never committed.

## Challenges

Pricing a pick honestly. A strong champion in a scarce role can be
the wrong pick in game two. The spend cost model prices scarcity
against the games remaining, and every recommendation shows its
reasons so a coach can argue with it. Keeping the JavaScript board
and the Python engine in agreement took the same rules and the same
scoring weights in both, covered by tests on the Python side and a
five minute judge verification in the README.

## Accomplishments

A tested rules engine, not a mockup: 161 tests covering Fearless
locking for both teams, bans not carrying over, duplicate refusal,
spend cost, recommendation legality, the full roster, export, save
and load validation, pool depth data, explainable breakdowns,
champion data profiles, counter and synergy heuristics, the pool
exhaustion forecast and the browser board data export.
A live board any judge can open with no build step and no network
needed beyond the page itself. Genuine, dated, committed Junie
build evidence with honest credits throughout.

## What we learned

Explainability is the feature. Coaches trust a suggestion they can
argue with more than a score they cannot. The same held for the
build itself: naming exactly what each tool produced, with dates,
made the workflow story stronger, not weaker.

## What is next

Coach entered power priors per team, GRID priors used locally
during the hackathon if access lands and never committed, and
richer profile priors once a coach can enter their own.

## Built with

Python, JavaScript, HTML, CSS, Riot Data Dragon, JetBrains Junie,
PyCharm project files, GitHub Pages.
