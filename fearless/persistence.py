"""Save and restore series as JSON, validating drafts through the engine."""

import json

from .engine import IllegalDraft, Series


def _draft_data(draft):
    return {f"{side}_{action}": list(getattr(draft, f"{side}_{action}"))
            for side in ("blue", "red") for action in ("picks", "bans")}


def save_series(series, path):
    """Write the completed games and current draft to a JSON file."""
    data = {"best_of": series.best_of,
            "games": [_draft_data(game) for game in series.games],
            "current": _draft_data(series.current)}
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def _replay_draft(series, data, context):
    if not isinstance(data, dict):
        raise ValueError(f"{context} must be an object")
    for side in ("blue", "red"):
        for action in ("picks", "bans"):
            key = f"{side}_{action}"
            names = data.get(key)
            if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
                raise ValueError(f"{context}.{key} must be a list of champion names")
            for name in names:
                try:
                    getattr(series, action[:-1])(side, name)
                except IllegalDraft as exc:
                    raise IllegalDraft(f"{context}.{key}: {exc}") from exc


def load_series(path, pool=None):
    """Read a saved series, rejecting malformed or illegal drafts."""
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("series must be an object")
    best_of = data.get("best_of")
    if type(best_of) is not int:
        raise ValueError("best_of must be 1, 3 or 5")
    series = Series(best_of=best_of, pool=pool)
    if pool is not None:
        series.pool = pool
    games = data.get("games")
    if not isinstance(games, list):
        raise ValueError("games must be a list")
    for index, game in enumerate(games):
        context = f"games[{index}]"
        _replay_draft(series, game, context)
        try:
            series.finish_game()
        except IllegalDraft as exc:
            raise IllegalDraft(f"{context}: {exc}") from exc
    _replay_draft(series, data.get("current"), "current")
    return series