# Junie guidelines

Project: Fearless Draft series planner for League of Legends pro play.
Python 3.12, no runtime dependencies, pytest for tests.

Rules for any agent working in this repo:
- Fearless constraint is the core invariant: a champion picked in an
  earlier game is unavailable to both teams for the rest of the series.
  Bans never carry over. Never weaken engine legality checks.
- Every recommendation must return plain language reasons a coach can
  argue with. No black box scores.
- No network calls at import time. The engine runs fully offline on the
  seed pool. Data Dragon refresh is explicit only.
- Keep tests green: run pytest before and after every change.
