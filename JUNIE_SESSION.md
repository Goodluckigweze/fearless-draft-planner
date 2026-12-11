# Junie task brief: first genuine Junie build session

Prepared 2026-12-11. Junie CLI 26.12.1 (4289.3) is installed on the
build machine from the official JetBrains installer. Running a task
needs authentication tied to the entrant's JetBrains account, which
holds the All Products Pack and AI Ultimate licences redeemed on
11 December 2026. Until that sign in happens, Junie has not written
any code in this repository, and the README and SPEC say so.

Once authenticated, run this bounded task from the repo root:

    junie --trust-project "Read .junie/guidelines.md first. Add a
    series plan export: a function in fearless/ that renders the
    current series state as plain text a coach can paste into chat,
    covering locked champions, pool depth by role with dry warnings,
    and the top three pick and ban suggestions with reasons. Add
    tests for it. Run the full pytest suite before and after. Do not
    change engine legality rules or scoring weights."

Acceptance: new tests pass, all 18 existing tests still pass, demo
still runs, and the commit message names Junie as the author tool
with the date. Then update the JetBrains section of README.md and
SPEC.md to state exactly what Junie produced.
