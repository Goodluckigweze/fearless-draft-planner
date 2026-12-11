import json
import os

from fearless import Series, recommend_pick
from fearless.champions import POOL, ROLES
from fearless.roster import ROLES_EXTRA, load_full_pool

APP = os.path.join(os.path.dirname(__file__), "..", "app")


def test_full_pool_covers_roster():
    pool = load_full_pool()
    assert len(pool) >= 170
    assert set(POOL) <= set(pool)


def test_every_champion_has_valid_roles():
    for champ in load_full_pool().values():
        assert champ.roles
        assert set(champ.roles) <= set(ROLES)
        assert 0.0 < champ.power <= 1.0


def test_seed_curation_wins_over_derived():
    pool = load_full_pool()
    for name, champ in POOL.items():
        assert pool[name] == champ


def test_no_uncurated_champions():
    pool = load_full_pool()
    for name in pool:
        assert name in POOL or name in ROLES_EXTRA


def test_missing_cache_falls_back_to_seed(tmp_path):
    pool = load_full_pool(cache_path=str(tmp_path / "nope.json"))
    assert pool == POOL


def test_series_runs_on_full_pool():
    s = Series(best_of=5, pool=load_full_pool())
    for side, name in [("blue", "Aatrox"), ("red", "Darius"),
                       ("blue", "Sejuani"), ("red", "Vi"),
                       ("blue", "Ahri"), ("red", "Azir"),
                       ("blue", "Kai'Sa"), ("red", "Ashe"),
                       ("blue", "Nautilus"), ("red", "Rakan")]:
        s.pick(side, name)
    s.finish_game()
    assert len(s.fearless_locked()) == 10
    recs = recommend_pick(s, "blue", top=5)
    assert len(recs) == 5
    assert all(name not in s.fearless_locked() for _, name, _ in recs)


def test_app_export_matches_pool():
    with open(os.path.join(APP, "champions.json")) as fh:
        rows = json.load(fh)
    pool = load_full_pool()
    assert len(rows) == len(pool)
    by_name = {r["name"]: r for r in rows}
    assert by_name["Ahri"]["roles"] == list(pool["Ahri"].roles)
    assert by_name["Ahri"]["curated"] is True
    with open(os.path.join(APP, "champions.js")) as fh:
        assert fh.read().startswith("window.CHAMPIONS = ")
