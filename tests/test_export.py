import pytest

from fearless import Series, export_series_plan, recommend_ban, recommend_pick
from fearless.champions import Champion, POOL, ROLES


GAME1 = [("blue", "Aatrox"), ("red", "K'Sante"),
         ("blue", "Sejuani"), ("red", "Vi"),
         ("blue", "Ahri"), ("red", "Azir"),
         ("blue", "Kai'Sa"), ("red", "Ashe"),
         ("blue", "Nautilus"), ("red", "Rakan")]


def play_game(series):
    for side, name in GAME1:
        series.pick(side, name)
    series.finish_game()


@pytest.mark.parametrize("side", ["blue", "red"])
def test_export_tracks_state_and_recommendations(side):
    series = Series(best_of=5)
    series.ban("blue", "Jax")
    play_game(series)
    series.pick("blue", "Orianna")
    series.pick("red", "Sylas")
    series.ban("red", "Lulu")
    before = (series.fearless_locked(), series.current.all_used(), len(series.games))

    text = export_series_plan(series, side)
    assert text.startswith(f"Game 2 of best of 5\nPlanning for: {side}\n")
    assert "Fearless locked (10): " + ", ".join(sorted(name for _, name in GAME1)) in text
    assert "Blue picks: Orianna" in text
    assert "Red picks: Sylas" in text
    assert "Blue bans: none" in text
    assert "Red bans: Lulu" in text
    assert "Jax" not in series.fearless_locked()
    for role, names in series.available_by_role().items():
        assert f"  {role}: {len(names)}\n" in text
    assert "Depth warnings:\n  none" in text
    for action, recommend in (("pick", recommend_pick), ("ban", recommend_ban)):
        section = text.split(f"Top {action} suggestions:\n", 1)[1].split("Top ban suggestions:", 1)[0]
        expected = recommend(series, side, top=3)
        assert section.rstrip().splitlines() == [
            f"  {name}: " + "; ".join(reasons) for _, name, reasons in expected
        ]
        assert all(name in series.available() and reasons for _, name, reasons in expected)
    assert (series.fearless_locked(), series.current.all_used(), len(series.games)) == before


@pytest.mark.parametrize(("extra", "depth", "warning"), [
    (("Lulu",), 1, "only 1 champions left for 4 games, our own picks alone will run dry"),
    (("Lulu", "Braum", "Leona", "Karma"), 4,
     "4 champions left for 4 games, thin if the opponent spends the same role"),
])
def test_export_shows_dry_and_thin_warnings(extra, depth, warning):
    pool = {name: champion for name, champion in POOL.items()
            if "support" not in champion.roles or name in ("Nautilus", "Rakan", "Ashe") + extra}
    series = Series(best_of=5, pool=pool)
    play_game(series)
    text = export_series_plan(series)
    assert f"  support: {depth}\n" in text
    assert f"WARNING support: {warning}" in text
    for warning in series.role_depth_warning():
        assert f"WARNING {warning}" in text


def test_export_empty_and_exhausted_pool():
    champion = Champion("Only", (ROLES[0],), frozenset(), 0.5)
    series = Series(best_of=1, pool={champion.name: champion})
    text = export_series_plan(series)
    assert "Fearless locked (0): none" in text
    assert "Top pick suggestions:\n  Only: patch power 0.50" in text
    assert "Top ban suggestions:\n  Only: patch power 0.50" in text
    series.ban("blue", "Only")
    text = export_series_plan(series)
    assert "Top pick suggestions:\n  none available" in text
    assert "Top ban suggestions:\n  none available" in text


def test_export_full_draft_slots_and_completed_series():
    series = Series(best_of=1)
    for side, name in GAME1:
        series.pick(side, name)
    for name in ("Jax", "Orianna", "Sylas", "Lulu", "Braum"):
        series.ban("blue", name)
    text = export_series_plan(series)
    assert "Top pick suggestions:\n  none (blue already has 5 picks)" in text
    assert "Top ban suggestions:\n  none (blue already has 5 bans)" in text
    series.finish_game()
    text = export_series_plan(series)
    assert text.startswith("Series complete: 1 of 1 games played\n")
    assert "Top pick suggestions:\n  none (series complete)" in text
    assert "Top ban suggestions:\n  none (series complete)" in text


def test_export_rejects_invalid_side():
    with pytest.raises(ValueError, match="side must be blue or red"):
        export_series_plan(Series(), "green")