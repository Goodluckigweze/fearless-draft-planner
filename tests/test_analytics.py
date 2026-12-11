import pytest

from fearless import ProfileCacheError, Series, forecast_series
from fearless.champions import Champion, POOL, ROLES


GAME1 = ["Aatrox", "K'Sante", "Sejuani", "Vi", "Ahri", "Azir",
         "Kai'Sa", "Ashe", "Nautilus", "Rakan"]
GAME2 = ["Renekton", "Ornn", "Lee Sin", "Sylas", "Orianna", "Corki",
         "Varus", "Ezreal", "Lulu", "Braum"]


def finish(series, picks):
    for i, name in enumerate(picks):
        series.pick("blue" if i % 2 == 0 else "red", name)
    series.finish_game()


def test_fresh_best_of_five_shape_and_flex_assumptions():
    result = forecast_series(Series())
    assert result["best_of"] == result["games_remaining"] == 5
    assert result["current_game"] == 1
    assert list(result["roles"]) == list(ROLES)
    assert [result["roles"][r]["available_now"] for r in ROLES] == [13, 12, 14, 12, 12]
    top = result["roles"]["top"]
    assert [p["game"] for p in top["projections"]] == [1, 2, 3, 4, 5]
    assert [p["expected_case"]["available"] for p in top["projections"]] == [13, 11, 9, 7, 5]
    assert [p["worst_case"]["available"] for p in top["projections"]] == [13, 3, 0, 0, 0]
    assert top["first_thin"]["worst_case"] == top["first_dry"]["worst_case"] == 3
    assert top["first_dry"]["expected_case"] is None
    assert "top" in top["warning"] and "game 3" in top["warning"]
    assert any("double count" in assumption for assumption in result["assumptions"])
    assert any("ten picks" in assumption for assumption in result["assumptions"])
    assert any("heuristic" in assumption for assumption in result["assumptions"])


def test_finished_games_count_picks_and_flexes_not_bans():
    series = Series()
    series.ban("blue", "Neeko")
    finish(series, GAME1)
    finish(series, GAME2)
    result = forecast_series(series)
    assert len(series.fearless_locked()) == 20
    assert result["current_game"] == 3
    assert result["games_remaining"] == 3
    assert [game["locked_picks"] for game in result["completed_games"]] == [10, 10]
    support = result["roles"]["support"]
    assert support["available_now"] == 7
    assert support["locked"] == 5
    assert [game["count"] for game in support["locked_by_game"]] == [3, 2]
    assert "Ashe" in support["locked_by_game"][0]["champions"]
    assert "Neeko" not in series.fearless_locked()
    assert result["roles"]["adc"]["locked"] == 5
    assert result["roles"]["mid"]["locked"] == 5


def test_dry_role_and_explicit_state():
    pool = {"Only": Champion("Only", ("top",), frozenset(), 0.5)}
    result = forecast_series(pool=pool, locked=set(), current_game=1, best_of=3, profiles={})
    top = result["roles"]["top"]
    assert top["first_thin"] == {"worst_case": 1, "expected_case": 1}
    assert top["first_dry"] == {"worst_case": 2, "expected_case": 2}
    assert "dry in game 2" in top["warning"]
    assert top["locked_by_game"] is None
    assert result["roles"]["mid"]["first_dry"]["expected_case"] == 1


@pytest.mark.parametrize("best_of", [1, 3, 5])
def test_series_lengths_and_completion(best_of):
    series = Series(best_of=best_of)
    result = forecast_series(series, profiles={})
    assert [p["game"] for p in result["roles"]["mid"]["projections"]] == list(range(1, best_of + 1))
    result = forecast_series(pool=POOL, locked=set(), current_game=best_of + 1,
                             best_of=best_of, profiles={})
    assert result["games_remaining"] == 0
    assert not result["roles"]["mid"]["projections"]
    assert "no games remain" in result["roles"]["mid"]["warning"]


def test_current_draft_picks_lock_bans_return_and_history_unchanged():
    series = Series(best_of=3)
    series.pick("blue", "Aatrox")
    series.ban("red", "Ambessa")
    result = forecast_series(series, profiles={})
    top = result["roles"]["top"]
    assert top["available_now"] == 11
    assert top["current_picks"] == top["current_bans"] == 1
    assert top["projections"][0]["expected_case"] == {"available": 13, "locked": 2}
    assert top["projections"][1]["expected_case"]["available"] == 11
    assert top["projections"][0]["worst_case"] == {"available": 13, "locked": 10}
    assert top["projections"][1]["worst_case"]["available"] == 3
    assert series.current.blue_picks == ["Aatrox"]
    assert series.current.red_bans == ["Ambessa"]


def test_balance_profiles_and_partial_unknowns_are_heuristic():
    pool = {name: POOL[name] for name in ("Aatrox", "Ahri", "Jinx")}
    result = forecast_series(Series(best_of=3, pool=pool))
    balance = result["balance"]
    assert balance["heuristic"] is True
    assert balance["profiled"] == 3
    assert balance["unprofiled"] == 0
    assert balance["damage_type"]["physical"]["available_now"] == 2
    assert balance["damage_type"]["magic"]["available_now"] == 1
    assert balance["range_class"]["melee"]["available_now"] == 1
    assert balance["range_class"]["ranged"]["available_now"] == 2
    assert balance["damage_type"]["physical"]["projections"][1]["expected_case"]["available"] == 0
    result = forecast_series(Series(pool=pool), profiles={"Ahri": {
        "damage_type": "magic", "range_class": "ranged"}})
    assert result["balance"]["unprofiled"] == 2
    assert result["balance"]["damage_type"]["unknown"]["available_now"] == 2


def test_balance_expected_proportion_accounts_for_current_bans_and_picks():
    series = Series(best_of=3)
    series.pick("blue", "Aatrox")
    series.ban("red", "Ahri")
    result = forecast_series(series)
    balance = result["balance"]
    for dimension in ("damage_type", "range_class"):
        entries = balance[dimension].values()
        assert sum(entry["available_now"] for entry in entries) == len(POOL) - 2
        for index, total in enumerate((len(POOL), len(POOL) - 10, len(POOL) - 20)):
            assert sum(entry["projections"][index]["expected_case"]["available"]
                       for entry in entries) == pytest.approx(total, abs=0.003)


def test_locked_outside_pool_are_reported():
    result = forecast_series(pool={"Ahri": POOL["Ahri"]}, locked={"Aatrox"},
                             current_game=2, best_of=3, profiles={})
    assert result["locked_outside_pool"] == ["Aatrox"]
    assert result["roles"]["mid"]["available_now"] == 1


def test_flex_picks_and_current_bans_affect_future_role_spending():
    series = Series(best_of=3)
    for side, name in [("blue", "Jax"), ("red", "Ambessa"), ("blue", "Trundle")]:
        series.pick(side, name)
    series.ban("red", "Rumble")
    top = forecast_series(series, profiles={})["roles"]["top"]
    assert top["available_now"] == 9
    assert top["projections"][0]["expected_case"]["locked"] == 3
    assert top["projections"][1]["expected_case"]["available"] == 10
    assert top["projections"][0]["worst_case"]["locked"] == 10
    assert top["projections"][1]["worst_case"]["available"] == 3


def test_missing_profile_cache_is_reported_without_hiding_depth(monkeypatch):
    def missing_profiles():
        raise ProfileCacheError("cache missing")

    monkeypatch.setattr("fearless.analytics.load_profiles", missing_profiles)
    result = forecast_series(Series())
    assert result["roles"]["top"]["available_now"] == 13
    assert "cache missing" in result["balance"]["profile_source"]
    assert result["balance"]["profiled"] == 0
    assert result["balance"]["damage_type"]["unknown"]["available_now"] == len(POOL)


@pytest.mark.parametrize("kwargs, message", [
    ({}, "provide series"),
    ({"series": "bad"}, "series must"),
    ({"series": Series(), "best_of": 3}, "do not combine"),
    ({"pool": None, "locked": set(), "current_game": 1, "best_of": 3}, "pool must"),
    ({"pool": {}, "locked": [], "current_game": 1, "best_of": 3}, "locked must"),
    ({"pool": {}, "locked": set(), "current_game": 0, "best_of": 3}, "current_game"),
    ({"pool": {}, "locked": set(), "current_game": 1, "best_of": 4}, "best_of"),
    ({"pool": {}, "locked": set(), "current_game": 1, "best_of": True}, "best_of"),
    ({"series": Series(), "profiles": []}, "profiles must"),
    ({"series": Series(), "profiles": {"Ahri": {}}}, "profile for Ahri"),
    ({"pool": {"bad": object()}, "locked": set(), "current_game": 1, "best_of": 1}, "valid roles"),
])
def test_invalid_inputs(kwargs, message):
    with pytest.raises(ValueError, match=message):
        forecast_series(**kwargs)