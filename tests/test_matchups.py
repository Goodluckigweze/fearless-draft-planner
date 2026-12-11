import copy

import pytest

from fearless import (counter_score, load_profiles, synergy_score, top_counters,
                      top_synergies)


@pytest.fixture(scope="module")
def profiles():
    return load_profiles()


def test_all_pair_scores_bounded_and_synergy_symmetric(profiles):
    for name in profiles:
        for other in profiles:
            counter, counter_reasons = counter_score(name, other, profiles)
            synergy, synergy_reasons = synergy_score(name, other, profiles)
            assert 0 <= counter <= 1
            assert 0 <= synergy <= 1
            assert counter_reasons and synergy_reasons
            assert (synergy, synergy_reasons) == synergy_score(other, name, profiles)


@pytest.mark.parametrize("score_pair", [counter_score, synergy_score])
def test_scores_and_reasons_are_deterministic(score_pair, profiles):
    first = score_pair("Lulu", "Jinx", profiles)
    assert first == score_pair("Lulu", "Jinx", profiles)
    assert all(isinstance(reason, str) and reason for reason in first[1])


def test_protection_and_scaling_beat_two_engage_supports(profiles):
    score, reasons = synergy_score("Lulu", "Jinx", profiles)
    tanks, _ = synergy_score("Leona", "Nautilus", profiles)
    assert score > tanks
    assert any("protection and scaling" in reason for reason in reasons)
    assert any("Lulu has peel, protect" in reason and "Jinx has scaling" in reason
               for reason in reasons)
    assert "scaling" in profiles["Jinx"]["tags"]
    assert "peel" in profiles["Lulu"]["tags"]


def test_peel_answers_dive_and_range_is_directional(profiles):
    score, reasons = counter_score("Lulu", "Zed", profiles)
    assert any("answers" in reason and "dive" in reason for reason in reasons)
    assert any("ranged" in reason and "melee" in reason for reason in reasons)
    assert score > counter_score("Zed", "Lulu", profiles)[0]


def test_counter_profile_contributions(profiles):
    sample = {name: copy.deepcopy(profiles[name]) for name in ("Lulu", "Jinx")}
    attacker, target = sample["Lulu"], sample["Jinx"]
    attacker.update(tags=frozenset(), damage_type="physical", range_class="ranged",
                    scaling="early")
    target.update(tags=frozenset(), range_class="melee", scaling="late")
    target["stats"].update(armor=20, spellblock=40)
    score, reasons = counter_score("Lulu", "Jinx", sample)
    assert score == 0.70
    assert any("armor 20 versus spellblock 40" in reason for reason in reasons)
    assert any("Growth-derived" in reason for reason in reasons)
    attacker["damage_type"] = "magic"
    assert counter_score("Lulu", "Jinx", sample)[0] == 0.54
    attacker["damage_type"] = "mixed"
    assert counter_score("Lulu", "Jinx", sample)[0] == 0.62


@pytest.mark.parametrize("armor,expected", [(34, 0.58), (35, 0.50),
                                             (45, 0.50), (46, 0.42)])
def test_counter_resistance_threshold(profiles, armor, expected):
    sample = {name: copy.deepcopy(profiles[name]) for name in ("Lulu", "Jinx")}
    sample["Lulu"].update(tags=frozenset(), damage_type="physical",
                          range_class="ranged", scaling="even")
    sample["Jinx"].update(tags=frozenset(), range_class="ranged", scaling="even")
    sample["Jinx"]["stats"].update(armor=armor, spellblock=40)
    assert counter_score("Lulu", "Jinx", sample)[0] == expected


def test_synergy_components_and_role_assignment(profiles):
    sample = {name: copy.deepcopy(profiles[name]) for name in ("Lulu", "Jinx")}
    first, second = sample["Lulu"], sample["Jinx"]
    first.update(tags=frozenset({"engage", "frontline"}), damage_type="magic",
                 range_class="melee", roles=("support",))
    second.update(tags=frozenset({"dive", "poke"}), damage_type="physical",
                  range_class="ranged", roles=("adc",))
    score, reasons = synergy_score("Lulu", "Jinx", sample)
    assert score == 0.77
    assert any("engage and dive" in reason for reason in reasons)
    assert any("frontline and poke" in reason for reason in reasons)
    second.update(damage_type="mixed", range_class="melee", roles=("support",))
    assert synergy_score("Lulu", "Jinx", sample)[0] == 0.59


@pytest.mark.parametrize("rank", [top_counters, top_synergies])
def test_rankings_exclude_self_locked_and_duplicates(rank, profiles):
    pool = ["Lulu", "Jinx", "Leona", "Nautilus", "Jinx"]
    result = rank("Lulu", pool, locked={"Leona"}, top=10, profiles=profiles)
    assert {name for _, name, _ in result} == {"Jinx", "Nautilus"}
    assert all(reasons for _, _, reasons in result)
    assert result == rank("Lulu", reversed(pool), locked=["Leona"], top=10,
                          profiles=profiles)
    assert result == sorted(result, key=lambda row: (-row[0], row[1]))
    score_pair = counter_score if rank is top_counters else synergy_score
    assert all((score, reasons) == score_pair(name, "Lulu", profiles)
               for score, name, reasons in result)
    assert rank("Lulu", pool, top=0, profiles=profiles) == []
    assert len(rank("Lulu", pool, top=1, profiles=profiles)) == 1


@pytest.mark.parametrize("rank", [top_counters, top_synergies])
def test_rankings_break_score_ties_alphabetically(rank, profiles):
    sample = {name: copy.deepcopy(profiles["Lulu"])
              for name in ("Target", "Alpha", "Beta")}
    result = rank("Target", ["Beta", "Alpha"], top=2, profiles=sample)
    assert result[0][0] == result[1][0]
    assert [name for _, name, _ in result] == ["Alpha", "Beta"]


@pytest.mark.parametrize("rank", [top_counters, top_synergies])
def test_empty_pool_and_mapping_pool(rank, profiles):
    assert rank("Jinx", [], profiles=profiles) == []
    assert rank("Jinx", {"Jinx": None, "Lulu": None}, profiles=profiles)[0][1] == "Lulu"


@pytest.mark.parametrize("score_pair", [counter_score, synergy_score])
def test_unknown_champion_in_pair(score_pair, profiles):
    for pair in [("Unknown", "Jinx"), ("Jinx", "Unknown")]:
        with pytest.raises(ValueError, match="Unknown champion: Unknown"):
            score_pair(*pair, profiles=profiles)


@pytest.mark.parametrize("rank", [top_counters, top_synergies])
def test_unknown_champion_in_rankings(rank, profiles):
    with pytest.raises(ValueError, match="Unknown champion: Unknown"):
        rank("Unknown", [], profiles=profiles)
    with pytest.raises(ValueError, match="Unknown champion: Unknown"):
        rank("Jinx", ["Unknown"], profiles=profiles)


@pytest.mark.parametrize("rank", [top_counters, top_synergies])
@pytest.mark.parametrize("top", [-1, 1.5, True])
def test_invalid_top(rank, top, profiles):
    with pytest.raises(ValueError, match="top must be a nonnegative integer"):
        rank("Jinx", [], top=top, profiles=profiles)


def test_default_profiles_are_loaded_on_demand():
    assert counter_score("Lulu", "Jinx")[1]
    assert synergy_score("Lulu", "Jinx")[1]
    assert top_counters("Jinx", ["Lulu"])[0][1] == "Lulu"
    assert top_synergies("Jinx", ["Lulu"])[0][1] == "Lulu"