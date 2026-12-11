"""Deterministic, offline estimates of series pool exhaustion.

Each role is projected independently. The expected scenario spends two
role-qualified champions per game, while the worst case spends up to all ten
picks on champions eligible for that role. A flex pick counts in every role
it can play, so role totals and independent worst cases cannot be added up.
These are planning scenarios, not probabilities or guaranteed legal drafts.
"""

from collections.abc import Mapping, Set

from .champions import ROLES
from .engine import Series
from .profiles import ProfileCacheError, load_profiles


ASSUMPTIONS = (
    "The series can reach best_of games; no early series victory is assumed.",
    "Each completed game locks its ten picks for both teams; bans never carry over.",
    "Current picks and bans are unavailable now, but only picks stay locked; "
    "current bans return next game. Current game start counts precede the draft.",
    "Expected role spending is two eligible champions per game, one per team; "
    "current picks eligible for the role count toward those two.",
    "Worst-case role spending is up to ten eligible picks per game, including "
    "current picks; remaining picks cannot use current bans.",
    "A flex champion counts in every eligible role, so role counts double count "
    "flex picks and independent role worst cases cannot be added together.",
    "Thin means at most two available at game start, dry means zero; "
    "a dry role is also thin. Future bans are not predicted.",
    "Forecasts cap spending at the available pool and assume completed drafts; "
    "a pool with fewer than ten available picks may not support a full draft.",
    "An explicit locked set has no per-game history; lock counts outside the "
    "supplied pool do not affect its forecasts.",
    "Balance is heuristic: damage compares Data Dragon attack and magic ratings, "
    "and range uses base attack range, not abilities or actual damage. "
    "Expected picks are proportional to available categories; worst cases "
    "independently target each category. Unknown profiles form their own category; "
    "fractional estimates are rounded to three decimal places.",
)


def _validate_pool(pool):
    if not isinstance(pool, Mapping):
        raise ValueError("pool must be a mapping of champion names to champions")
    for name, champion in pool.items():
        if not isinstance(name, str) or not name:
            raise ValueError("pool champion names must be nonempty strings")
        roles = getattr(champion, "roles", None)
        if (not isinstance(roles, (tuple, list, set, frozenset)) or not roles
                or any(role not in ROLES for role in roles)):
            raise ValueError(f"pool champion {name} must have valid roles")


def _first_game(projections, case, limit):
    return next((entry["game"] for entry in projections
                 if entry[case]["available"] <= limit), None)


def _role_forecast(role, pool, locked, current_picks, current_bans,
                   current_game, best_of, history):
    eligible = {name for name, champion in pool.items() if role in champion.roles}
    start = eligible - locked
    picked = len(start & current_picks)
    banned = len(start & current_bans)
    free = len(start - current_picks - current_bans)
    slots = 10 - len(current_picks)
    worst = expected = len(start)
    projections = []
    for game in range(current_game, best_of + 1):
        if game == current_game:
            worst_spend = picked + min(slots, free)
            expected_spend = picked + min(max(2 - picked, 0), slots, free)
        else:
            worst_spend = min(10, worst)
            expected_spend = min(2, expected)
        projections.append({
            "game": game,
            "worst_case": {"available": worst, "locked": worst_spend},
            "expected_case": {"available": expected, "locked": expected_spend},
        })
        worst -= worst_spend
        expected -= expected_spend

    first_thin = {case: _first_game(projections, case, 2)
                  for case in ("worst_case", "expected_case")}
    first_dry = {case: _first_game(projections, case, 0)
                 for case in ("worst_case", "expected_case")}
    if not projections:
        warning = f"{role}: no games remain."
    else:
        warning = (f"{role}: {free} available now; worst case first thin in "
                   f"{_game_text(first_thin['worst_case'])} and dry in "
                   f"{_game_text(first_dry['worst_case'])}; expected case "
                   f"first thin in {_game_text(first_thin['expected_case'])} "
                   f"and dry in {_game_text(first_dry['expected_case'])}.")
    return {
        "available_now": free,
        "locked": len(eligible & locked),
        "current_picks": picked,
        "current_bans": banned,
        "locked_by_game": (None if history is None else [
            {"game": number, "count": len(names & eligible),
             "champions": sorted(names & eligible)}
            for number, names in history
        ]),
        "projections": projections,
        "first_thin": first_thin,
        "first_dry": first_dry,
        "warning": warning,
    }


def _game_text(game):
    return f"game {game}" if game is not None else "no remaining game"


def _balance_dimension(field, labels, pool, profiles, locked, current_picks,
                       current_bans, current_game, best_of):
    start_names = set(pool) - locked
    free_names = start_names - current_picks - current_bans
    slots = 10 - len(current_picks)
    free_total = len(free_names)
    total_after = len(start_names) - len(start_names & current_picks) - min(slots, free_total)
    result = {}
    for label in (*labels, "unknown"):
        names = {name for name in pool
                 if profiles.get(name, {}).get(field, "unknown") == label}
        start = len(names & start_names)
        picked = len(names & start_names & current_picks)
        free = len(names & free_names)
        worst = expected = start
        projections = []
        expected_total = total_after
        for game in range(current_game, best_of + 1):
            if game == current_game:
                worst_spend = picked + min(slots, free)
                expected_spend = picked + (free * min(slots, free_total) / free_total
                                            if free_total else 0)
            else:
                worst_spend = min(10, worst)
                expected_spend = (expected * min(10, expected_total) / expected_total
                                  if expected_total else 0)
                expected_total = max(0, expected_total - 10)
            projections.append({
                "game": game,
                "worst_case": {"available": round(worst, 3),
                               "locked": round(worst_spend, 3)},
                "expected_case": {"available": round(expected, 3),
                                  "locked": round(expected_spend, 3)},
            })
            worst -= worst_spend
            expected -= expected_spend
        result[label] = {"available_now": free, "projections": projections}
    return result


def forecast_series(series=None, pool=None, *, locked=None, current_game=None,
                    best_of=None, profiles=None):
    """Forecast role depth and heuristic profile balance through the series.

    Pass a Series, optionally with a different pool, or pass pool, locked,
    current_game (one-based, best_of + 1 when complete), and best_of. The
    explicit form has no current draft or per-game lock history. Champions
    outside the supplied pool are reported but do not affect its counts.
    Profiles default to the offline cache; pass a mapping to supply your own.
    All assumptions and the first thin/dry game for both scenarios are returned.
    """
    if series is not None:
        if not isinstance(series, Series):
            raise ValueError("series must be a Series")
        if locked is not None or current_game is not None or best_of is not None:
            raise ValueError("do not combine series with locked, current_game or best_of")
        pool = series.pool if pool is None else pool
        locked = series.fearless_locked()
        best_of = series.best_of
        current_game = len(series.games) + 1
        picks = series.current.blue_picks + series.current.red_picks
        bans = series.current.blue_bans + series.current.red_bans
        history = [(i, set(game.blue_picks + game.red_picks))
                   for i, game in enumerate(series.games, 1)]
    else:
        if locked is None or current_game is None or best_of is None:
            raise ValueError("provide series or locked, current_game and best_of")
        picks, bans, history = [], [], None
    _validate_pool(pool)
    if isinstance(best_of, bool) or best_of not in (1, 3, 5) or not isinstance(best_of, int):
        raise ValueError("best_of must be 1, 3 or 5")
    if (isinstance(current_game, bool) or not isinstance(current_game, int)
            or not 1 <= current_game <= best_of + 1):
        raise ValueError("current_game must be between 1 and best_of + 1")
    if not isinstance(locked, Set) or any(not isinstance(name, str) or not name for name in locked):
        raise ValueError("locked must be a set of champion names")
    if (len(picks) > 10 or len(set(picks + bans)) != len(picks + bans)
            or set(picks + bans) & locked
            or (current_game > best_of and (picks or bans))):
        raise ValueError("invalid current draft for series state")
    locked, current_picks, current_bans = set(locked), set(picks), set(bans)
    profile_note = "Profiles supplied by caller."
    if profiles is None:
        try:
            profiles = load_profiles()
            profile_note = "Profiles loaded from the offline Data Dragon cache."
        except ProfileCacheError as exc:
            profiles = {}
            profile_note = f"Profiles unavailable: {exc}"
    if not isinstance(profiles, Mapping):
        raise ValueError("profiles must be a mapping")
    for name in set(pool) & profiles.keys():
        profile = profiles[name]
        if (not isinstance(profile, Mapping)
                or profile.get("damage_type") not in ("physical", "magic", "mixed")
                or profile.get("range_class") not in ("melee", "ranged")):
            raise ValueError(f"profile for {name} must have valid damage_type and range_class")

    roles = {role: _role_forecast(role, pool, locked, current_picks, current_bans,
                                  current_game, best_of, history)
             for role in ROLES}
    balance = {
        "heuristic": True,
        "profile_source": profile_note,
        "profiled": len(set(pool) & profiles.keys()),
        "unprofiled": len(set(pool) - profiles.keys()),
        "damage_type": _balance_dimension(
            "damage_type", ("physical", "magic", "mixed"), pool, profiles, locked,
            current_picks, current_bans, current_game, best_of),
        "range_class": _balance_dimension(
            "range_class", ("melee", "ranged"), pool, profiles, locked,
            current_picks, current_bans, current_game, best_of),
    }
    return {
        "best_of": best_of,
        "current_game": current_game,
        "games_remaining": max(best_of - current_game + 1, 0),
        "assumptions": list(ASSUMPTIONS),
        "locked_outside_pool": sorted(locked - set(pool)),
        "completed_games": (None if history is None else [
            {"game": number, "locked_picks": len(names), "champions": sorted(names)}
            for number, names in history
        ]),
        "roles": roles,
        "balance": balance,
    }