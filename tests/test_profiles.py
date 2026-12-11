import copy
import json

import pytest

from fearless import ProfileCacheError, load_profiles
from fearless.champions import ROLES
from fearless.roster import CACHE_PATH, CLASS_TAGS, load_full_pool


INFO_FIELDS = {"attack", "defense", "magic", "difficulty"}
STAT_LIMITS = {
    "hp": (1, 5000), "hpperlevel": (0, 500),
    "armor": (0, 1000), "armorperlevel": (0, 30),
    "spellblock": (0, 1000), "spellblockperlevel": (0, 30),
    "attackrange": (1, 5000), "attackdamage": (0, 500),
    "attackdamageperlevel": (0, 30), "attackspeed": (0.01, 5),
    "attackspeedperlevel": (0, 30),
}


@pytest.fixture
def cache():
    with open(CACHE_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def write_cache(tmp_path, cache):
    path = tmp_path / "champions.json"
    path.write_text(json.dumps(cache), encoding="utf-8")
    return path


def test_profiles_cover_full_roster_and_preserve_sources(cache):
    profiles = load_profiles()
    roster = load_full_pool()
    entries = {entry["name"]: entry for entry in cache["data"].values()}
    assert len(profiles) >= 170
    assert profiles.keys() == roster.keys() == entries.keys()
    for name, profile in profiles.items():
        entry = entries[name]
        assert profile["name"] == name
        assert profile["roles"] == roster[name].roles
        assert profile["roles"] and set(profile["roles"]) <= set(ROLES)
        assert profile["tags"] == roster[name].tags
        assert profile["class_tags"] == tuple(entry["tags"])
        assert profile["class_tags"] and set(profile["class_tags"]) <= set(CLASS_TAGS)
        assert profile["partype"] == entry["partype"]
        assert set(profile["info"]) == set(INFO_FIELDS)
        assert all(profile["info"][key] == entry["info"][key]
                   and 0 <= profile["info"][key] <= 10 for key in INFO_FIELDS)
        assert set(profile["stats"]) == set(STAT_LIMITS)
        assert all(profile["stats"][key] == entry["stats"][key]
                   and low <= profile["stats"][key] <= high
                   for key, (low, high) in STAT_LIMITS.items())
        assert profile["damage_type"] in {"physical", "magic", "mixed"}
        assert profile["range_class"] in {"melee", "ranged"}
        assert profile["scaling"] in {"early", "even", "late"}


def test_known_champions():
    profiles = load_profiles()
    assert profiles["Jinx"]["range_class"] == "ranged"
    assert profiles["Jinx"]["damage_type"] == "physical"
    assert profiles["Ahri"]["damage_type"] == "magic"
    assert profiles["Aatrox"]["range_class"] == "melee"


@pytest.mark.parametrize("attack,magic,expected", [
    (5, 4, "physical"), (4, 5, "magic"), (5, 5, "mixed"),
    (0, 0, "mixed"),
])
def test_damage_derivation(tmp_path, cache, attack, magic, expected):
    cache["data"]["Aatrox"]["info"].update(attack=attack, magic=magic)
    profile = load_profiles(write_cache(tmp_path, cache))["Aatrox"]
    assert profile["damage_type"] == expected


@pytest.mark.parametrize("attackrange,expected", [(300, "melee"), (301, "ranged")])
def test_range_boundary(tmp_path, cache, attackrange, expected):
    cache["data"]["Aatrox"]["stats"]["attackrange"] = attackrange
    profile = load_profiles(write_cache(tmp_path, cache))["Aatrox"]
    assert profile["range_class"] == expected


@pytest.mark.parametrize("speed_growth,expected", [
    (1.2, "early"), (1.5, "even"), (4.5, "even"), (4.8, "late"),
])
def test_scaling_boundaries(tmp_path, cache, speed_growth, expected):
    cache["data"]["Aatrox"]["stats"].update(
        hpperlevel=100, armorperlevel=4, spellblockperlevel=1.5,
        attackspeedperlevel=speed_growth)
    profile = load_profiles(write_cache(tmp_path, cache))["Aatrox"]
    assert profile["scaling"] == expected


@pytest.mark.parametrize("field,value", [
    ("hpperlevel", 1), ("armorperlevel", 0),
    ("spellblockperlevel", 0), ("attackspeedperlevel", 0),
])
def test_each_scaling_growth_affects_label(tmp_path, cache, field, value):
    stats = cache["data"]["Aatrox"]["stats"]
    stats.update(hpperlevel=100, armorperlevel=4, spellblockperlevel=1.5,
                 attackspeedperlevel=3)
    assert load_profiles(write_cache(tmp_path, cache))["Aatrox"]["scaling"] == "even"
    stats[field] = value
    assert load_profiles(write_cache(tmp_path, cache))["Aatrox"]["scaling"] == "early"


def test_missing_or_unreadable_cache_fails(tmp_path):
    with pytest.raises(ProfileCacheError, match="Cannot read Data Dragon cache"):
        load_profiles(tmp_path / "missing.json")
    with pytest.raises(ProfileCacheError, match="Cannot read Data Dragon cache"):
        load_profiles(tmp_path)


@pytest.mark.parametrize("content", ["not json", "{", "null", "{}", '{"data": {}}'])
def test_invalid_cache_structure_fails(tmp_path, content):
    path = tmp_path / "invalid.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ProfileCacheError, match="Data Dragon cache"):
        load_profiles(path)


def test_duplicate_json_keys_fail(tmp_path):
    path = tmp_path / "duplicate.json"
    path.write_text('{"data": {}, "data": {}}', encoding="utf-8")
    with pytest.raises(ProfileCacheError, match="duplicate key data"):
        load_profiles(path)


@pytest.mark.parametrize("field,value", [
    ("tags", []), ("tags", ["Unknown"]), ("tags", ["Mage", "Mage"]),
    ("partype", None), ("info", None), ("stats", None),
])
def test_invalid_champion_fields_fail(tmp_path, cache, field, value):
    cache["data"]["Aatrox"][field] = value
    with pytest.raises(ProfileCacheError, match="Data Dragon cache"):
        load_profiles(write_cache(tmp_path, cache))


@pytest.mark.parametrize("section,field,value", [
    ("info", "attack", None), ("info", "magic", 11),
    ("info", "difficulty", 1.5), ("info", "defense", True),
    ("stats", "hp", -1), ("stats", "attackrange", 0),
    ("stats", "attackspeed", float("nan")),
    ("stats", "armorperlevel", float("inf")),
    ("stats", "attackdamageperlevel", "0"),
    ("stats", "hp", 10 ** 400),
])
def test_invalid_numeric_fields_fail(tmp_path, cache, section, field, value):
    cache["data"]["Aatrox"][section][field] = value
    with pytest.raises(ProfileCacheError, match=field):
        load_profiles(write_cache(tmp_path, cache))


def test_missing_champion_and_field_fail(tmp_path, cache):
    del cache["data"]["Aatrox"]["stats"]["hpperlevel"]
    with pytest.raises(ProfileCacheError, match="hpperlevel"):
        load_profiles(write_cache(tmp_path, cache))
    del cache["data"]["Aatrox"]
    with pytest.raises(ProfileCacheError, match="missing roster champions: Aatrox"):
        load_profiles(write_cache(tmp_path, cache))


def test_missing_nonseed_champion_fails(tmp_path, cache):
    del cache["data"]["Darius"]
    with pytest.raises(ProfileCacheError, match="missing roster champions: Darius"):
        load_profiles(write_cache(tmp_path, cache))


def test_corrupt_nonseed_tags_fail(tmp_path, cache):
    cache["data"]["Darius"]["tags"] = None
    with pytest.raises(ProfileCacheError, match="Data Dragon cache"):
        load_profiles(write_cache(tmp_path, cache))


def test_duplicate_champion_name_fails(tmp_path, cache):
    cache["data"]["duplicate"] = copy.deepcopy(cache["data"]["Aatrox"])
    with pytest.raises(ProfileCacheError, match="duplicate champion Aatrox"):
        load_profiles(write_cache(tmp_path, cache))