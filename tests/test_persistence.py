import json

import pytest

from fearless import IllegalDraft, Series, load_series, save_series
from fearless.champions import Champion


GAME1 = [("blue", "Aatrox"), ("red", "K'Sante"),
         ("blue", "Sejuani"), ("red", "Vi"),
         ("blue", "Ahri"), ("red", "Azir"),
         ("blue", "Kai'Sa"), ("red", "Ashe"),
         ("blue", "Nautilus"), ("red", "Rakan")]
GAME2 = [("blue", "Jax"), ("red", "Ornn"),
         ("blue", "Lee Sin"), ("red", "Sylas"),
         ("blue", "Orianna"), ("red", "Corki"),
         ("blue", "Varus"), ("red", "Ezreal"),
         ("blue", "Lulu"), ("red", "Braum")]


def mid_series():
    series = Series(best_of=5)
    series.ban("blue", "Jax")
    series.ban("red", "Gnar")
    for side, name in GAME1:
        series.pick(side, name)
    series.finish_game()
    series.ban("blue", "Gnar")
    series.ban("red", "Camille")
    for side, name in GAME2:
        series.pick(side, name)
    series.finish_game()
    series.ban("blue", "Gnar")
    series.ban("red", "Rumble")
    series.pick("blue", "Renekton")
    series.pick("red", "Ambessa")
    return series


def test_round_trip_mid_series_and_fearless_locks(tmp_path):
    series = mid_series()
    path = tmp_path / "series.json"
    save_series(series, path)
    loaded = load_series(path)

    assert loaded.best_of == 5
    assert loaded.games == series.games
    assert loaded.current == series.current
    assert loaded.fearless_locked() == series.fearless_locked()
    assert loaded.available() == series.available()
    assert "Jax" in loaded.games[1].blue_picks
    assert "Gnar" not in loaded.fearless_locked()
    for side in ("blue", "red"):
        with pytest.raises(IllegalDraft, match="fearless locked"):
            loaded.pick(side, "Ahri")
        with pytest.raises(IllegalDraft, match="fearless locked"):
            loaded.ban(side, "Azir")


def test_current_complete_draft_stays_current(tmp_path):
    series = Series(best_of=3)
    for side, name in GAME1:
        series.pick(side, name)
    path = tmp_path / "series.json"
    save_series(series, path)

    loaded = load_series(path)
    assert loaded.games == []
    assert loaded.current == series.current
    assert loaded.fearless_locked() == set()
    loaded.finish_game()
    assert loaded.fearless_locked() == {name for _, name in GAME1}


@pytest.mark.parametrize("location", ["current", "completed"])
def test_refuse_tampered_locked_pick(tmp_path, location):
    path = tmp_path / "series.json"
    save_series(mid_series(), path)
    data = json.loads(path.read_text(encoding="utf-8"))
    draft = data["current"] if location == "current" else data["games"][1]
    draft["red_picks"][0] = "Ahri"
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(IllegalDraft, match="Ahri.*fearless locked"):
        load_series(path)


@pytest.mark.parametrize("location", ["current", "completed"])
def test_refuse_unknown_champion(tmp_path, location):
    path = tmp_path / "series.json"
    save_series(mid_series(), path)
    data = json.loads(path.read_text(encoding="utf-8"))
    draft = data["current"] if location == "current" else data["games"][0]
    draft["blue_bans"][0] = "Unknown Champion"
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(IllegalDraft, match="unknown champion: Unknown Champion"):
        load_series(path)


def test_load_uses_supplied_pool(tmp_path):
    champion = Champion("Custom", ("mid",), frozenset(), 0.5)
    pool = {champion.name: champion}
    series = Series(best_of=1, pool=pool)
    series.pick("blue", "Custom")
    path = tmp_path / "series.json"
    save_series(series, path)

    assert load_series(path, pool=pool).current == series.current
    with pytest.raises(IllegalDraft, match="unknown champion: Custom"):
        load_series(path)
    with pytest.raises(IllegalDraft, match="unknown champion: Custom"):
        load_series(path, pool={})


@pytest.mark.parametrize(("change", "error"), [
    (lambda data: data.update(best_of=4), "best_of"),
    (lambda data: data.update(best_of=True), "best_of"),
    (lambda data: data.update(games={}), "games must be a list"),
    (lambda data: data.update(current=None), "current must be an object"),
    (lambda data: data["current"].update(blue_picks="Ahri"), "current.blue_picks"),
    (lambda data: data["current"].update(red_bans=[None]), "current.red_bans"),
])
def test_refuse_malformed_data(tmp_path, change, error):
    path = tmp_path / "series.json"
    save_series(mid_series(), path)
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match=error):
        load_series(path)


@pytest.mark.parametrize(("change", "error"), [
    (lambda data: data["games"][0]["blue_picks"].pop(), "both teams need 5 picks"),
    (lambda data: data["current"]["blue_bans"].append("Renekton"), "already used"),
    (lambda data: data["current"].update(blue_bans=["Gnar", "Camille", "Rumble",
                                                    "Aurora", "Xin Zhao", "Viktor"]),
     "already has 5 bans"),
])
def test_refuse_illegal_drafts(tmp_path, change, error):
    path = tmp_path / "series.json"
    save_series(mid_series(), path)
    data = json.loads(path.read_text(encoding="utf-8"))
    change(data)
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(IllegalDraft, match=error):
        load_series(path)