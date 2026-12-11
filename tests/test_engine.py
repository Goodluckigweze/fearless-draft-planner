import pytest

from fearless import Series, IllegalDraft, recommend_pick, recommend_ban

GAME1 = [("blue", "Aatrox"), ("red", "K'Sante"), ("blue", "Sejuani"),
         ("red", "Vi"), ("blue", "Ahri"), ("red", "Azir"),
         ("blue", "Kai'Sa"), ("red", "Ashe"), ("blue", "Nautilus"),
         ("red", "Rakan")]


def played_game1():
    s = Series(best_of=5)
    for side, name in GAME1:
        s.pick(side, name)
    s.finish_game()
    return s


def test_fearless_lock_both_teams():
    s = played_game1()
    assert "Ahri" in s.fearless_locked()
    with pytest.raises(IllegalDraft):
        s.pick("red", "Ahri")  # blue picked her, red cannot either
    with pytest.raises(IllegalDraft):
        s.ban("blue", "Azir")  # cannot ban a locked champion


def test_bans_do_not_carry_over():
    s = Series(best_of=3)
    s.ban("blue", "Ahri")
    for side, name in GAME1:
        if name == "Ahri":
            name = "Orianna"
        s.pick(side, name)
    s.finish_game()
    s.pick("blue", "Ahri")  # banned game 1, pickable game 2
    assert "Ahri" in s.current.blue_picks


def test_duplicate_in_game_illegal():
    s = Series()
    s.pick("blue", "Ahri")
    with pytest.raises(IllegalDraft):
        s.pick("red", "Ahri")
    with pytest.raises(IllegalDraft):
        s.ban("red", "Ahri")


def test_pick_cap_and_finish_gate():
    s = Series()
    with pytest.raises(IllegalDraft):
        s.finish_game()
    for name in ["Aatrox", "Sejuani", "Ahri", "Kai'Sa", "Nautilus"]:
        s.pick("blue", name)
    with pytest.raises(IllegalDraft):
        s.pick("blue", "Jax")


def test_unknown_champion():
    s = Series()
    with pytest.raises(IllegalDraft):
        s.pick("blue", "Not A Champion")


def test_available_by_role_excludes_locked():
    s = played_game1()
    by_role = s.available_by_role()
    assert "Ahri" not in by_role["mid"]
    assert "Orianna" in by_role["mid"]


def test_spend_cost_rises_as_depth_falls():
    s = played_game1()
    cheap = s.spend_cost("Jax")       # top and jungle depth remain
    assert 0 < cheap <= 1
    s2 = played_game1()
    for side, name in [("blue", "Renekton"), ("red", "Ornn"),
                       ("blue", "Lee Sin"), ("red", "Sylas"),
                       ("blue", "Orianna"), ("red", "Corki"),
                       ("blue", "Varus"), ("red", "Ezreal"),
                       ("blue", "Lulu"), ("red", "Braum")]:
        s2.pick(side, name)
    s2.finish_game()
    # support depth is now thin, remaining supports cost more to spend
    assert s2.spend_cost("Renata Glasc") > s.spend_cost("Renata Glasc")


def test_role_depth_warning_fires():
    from fearless.champions import POOL
    small = {k: v for k, v in POOL.items()
             if "support" not in v.roles or k in
             ("Nautilus", "Rakan", "Lulu", "Braum", "Renata Glasc", "Ashe")}
    s = Series(best_of=5, pool=small)
    for side, name in GAME1:
        s.pick(side, name)
    s.finish_game()
    for side, name in [("blue", "Renekton"), ("red", "Ornn"),
                       ("blue", "Lee Sin"), ("red", "Sylas"),
                       ("blue", "Orianna"), ("red", "Corki"),
                       ("blue", "Varus"), ("red", "Ezreal"),
                       ("blue", "Lulu"), ("red", "Braum")]:
        s.pick(side, name)
    s.finish_game()
    warnings = s.role_depth_warning()
    assert any("support" in w for w in warnings)


def test_recommendations_have_reasons_and_respect_role():
    s = played_game1()
    recs = recommend_pick(s, "blue", role="mid", top=3)
    assert recs and all(r[2] for r in recs)
    assert all("mid" in s.pool[r[1]].roles for r in recs)
    assert "Ahri" not in [r[1] for r in recs]  # fearless locked


def test_ban_recommendations_exclude_locked():
    s = played_game1()
    bans = recommend_ban(s, "blue", top=5)
    assert not ({"Ahri", "Azir", "Kai'Sa"} & {b[1] for b in bans})


def test_best_of_validation():
    with pytest.raises(ValueError):
        Series(best_of=4)
