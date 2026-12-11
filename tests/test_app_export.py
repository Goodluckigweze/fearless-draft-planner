import json

from fearless.profiles import ProfileCacheError, load_profiles
from fearless.roster import CLASS_TAGS
from scripts import export_app_data


def test_export_profiles_cover_roster():
    rows = export_app_data.champion_rows()
    profiles = load_profiles()
    assert len(rows) == 173
    assert {row["name"] for row in rows} == set(profiles)
    for row in rows:
        profile = profiles[row["name"]]
        assert row["damage_type"] in {"physical", "magic", "mixed"}
        assert row["range_class"] in {"melee", "ranged"}
        assert row["scaling"] in {"early", "even", "late"}
        assert row["class_tags"] and set(row["class_tags"]) <= set(CLASS_TAGS)
        for field in ("damage_type", "range_class", "scaling", "class_tags"):
            assert row[field] == profile[field]


def test_export_without_profiles(monkeypatch):
    def unavailable():
        raise ProfileCacheError("cache unavailable")

    monkeypatch.setattr(export_app_data, "load_profiles", unavailable)
    rows = export_app_data.champion_rows()
    assert rows
    assert all("damage_type" not in row for row in rows)


def test_export_writes_matching_json_and_script(tmp_path, monkeypatch):
    monkeypatch.setattr(export_app_data, "APP_DIR", str(tmp_path))
    export_app_data.main()
    rows = json.loads((tmp_path / "champions.json").read_text())
    script = (tmp_path / "champions.js").read_text()
    assert script.startswith("window.CHAMPIONS = ") and script.endswith(";\n")
    assert json.loads(script[len("window.CHAMPIONS = "):-2]) == rows
    assert len(rows) == 173