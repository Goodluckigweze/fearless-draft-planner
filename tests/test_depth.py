import pytest

from fearless import Series, pool_depth
from fearless.champions import Champion, ROLES


GAME1 = [
    ("blue", "Aatrox"), ("red", "K'Sante"),
    ("blue", "Sejuani"), ("red", "Vi"),
    ("blue", "Ahri"), ("red", "Azir"),
    ("blue", "Kai'Sa"), ("red", "Ashe"),
    ("blue", "Nautilus"), ("red", "Rakan"),
]

GAME2 = [
    ("blue", "Renekton"), ("red", "Ornn"),
    ("blue", "Lee Sin"), ("red", "Sylas"),
    ("blue", "Orianna"), ("red", "Corki"),
    ("blue", "Varus"), ("red", "Ezreal"),
    ("blue", "Lulu"), ("red", "Braum"),
]


def finish_game(series, picks):
    for side, name in picks:
        series.pick(side, name)
    series.finish_game()


def test_fresh_series_depth():
    depths = pool_depth(Series(best_of=5))

    assert [entry["role"] for entry in depths] == list(ROLES)
    assert [entry["available"] for entry in depths] == [13, 12, 14, 12, 12]
    assert all(entry["locked"] == 0 for entry in depths)
    assert all(entry["games_remaining"] == 5 for entry in depths)
    assert all(entry["status"] == "healthy" for entry in depths)
    assert all(entry["bar_fraction"] == 1 for entry in depths)
    assert depths[0]["top_champions"] == ["Aatrox", "Ambessa", "K'Sante"]


def test_finished_games_shrink_pool_and_bans_do_not_carry_over():
    series = Series(best_of=5)
    series.ban("blue", "Neeko")
    finish_game(series, GAME1)
    first = {entry["role"]: entry for entry in pool_depth(series)}

    assert first["support"]["available"] == 9
    assert first["support"]["locked"] == 3
    assert first["support"]["bar_fraction"] == 9 / 12
    assert first["support"]["games_remaining"] == 4
    assert "Neeko" in series.available_by_role()["support"]
    assert "Ashe" not in first["support"]["top_champions"]

    series.ban("blue", "Neeko")
    current_support = pool_depth(series)[4]
    assert current_support["available"] == 8
    assert current_support["locked"] == 3
    assert current_support["bar_fraction"] == 8 / 11

    finish_game(series, GAME2)
    second = {entry["role"]: entry for entry in pool_depth(series)}
    assert second["jungle"]["locked"] == 4
    assert second["mid"]["locked"] == 5
    assert second["adc"]["locked"] == 5
    assert second["support"]["locked"] == 5
    assert second["support"]["available"] == 7
    assert second["support"]["games_remaining"] == 3
    assert second["support"]["bar_fraction"] == 7 / 12


@pytest.mark.parametrize("count,status", [
    (0, "dry"), (2, "dry"), (4, "dry"), (5, "thin"),
    (9, "thin"), (10, "healthy"),
])
def test_status_thresholds(count, status):
    pool = {
        f"Top {i}": Champion(f"Top {i}", ("top",), frozenset(), i / 10)
        for i in range(count)
    }
    pool["Other"] = Champion("Other", ("mid",), frozenset(), 0.5)
    top = pool_depth(Series(best_of=5, pool=pool))[0]
    assert top["available"] == count
    assert top["status"] == status
    assert top["bar_fraction"] == (1 if count else 0)
    assert top["top_champions"] == [
        f"Top {i}" for i in range(count - 1, max(count - 4, -1), -1)
    ]


def test_current_draft_excludes_picks_and_bans_without_locking_them():
    series = Series(best_of=3)
    series.pick("blue", "Aatrox")
    series.ban("red", "Ambessa")
    top = pool_depth(series)[0]

    assert top["available"] == 11
    assert top["locked"] == 0
    assert top["bar_fraction"] == 1
    assert "Aatrox" not in top["top_champions"]
    assert "Ambessa" not in top["top_champions"]


def test_completed_series_and_fraction_bounds():
    series = Series(best_of=1)
    finish_game(series, GAME1)
    depths = pool_depth(series)

    assert all(entry["games_remaining"] == 0 for entry in depths)
    assert all(entry["status"] == "healthy" for entry in depths)
    assert all(0 <= entry["bar_fraction"] <= 1 for entry in depths)


def test_fully_locked_role_has_zero_fraction():
    pool = {
        name: Champion(name, ("top",), frozenset(), 0.5)
        for _, name in GAME1
    }
    series = Series(best_of=1, pool=pool)
    finish_game(series, GAME1)
    top = pool_depth(series)[0]

    assert top["available"] == 0
    assert top["locked"] == 10
    assert top["bar_fraction"] == 0
    assert top["top_champions"] == []
    assert top["games_remaining"] == 0
    assert top["status"] == "healthy"