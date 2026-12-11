import pytest

from fearless import Series, explain_pick, recommend_pick
from fearless.champions import Champion


@pytest.mark.parametrize("side", ["blue", "red"])
def test_breakdown_matches_every_recommendation(side):
    series = Series()
    series.pick("blue", "Ahri")
    series.pick("red", "Aatrox")
    before = (series.current.blue_picks[:], series.current.red_picks[:])
    for score, name, reasons in recommend_pick(series, side, top=len(series.pool)):
        result = explain_pick(series, side, name)
        breakdown = result["breakdown"]
        assert result["champion"] == name
        assert result["legal"] is True
        assert breakdown["total_score"] == score
        assert score == pytest.approx(round(
            breakdown["power"] + breakdown["composition_fit_bonus"]
            + breakdown["counter_bonus"] - breakdown["spend_penalty"]
            + breakdown["flex_bonus"], 3))
        assert all(reason in result["reasons"] for reason in reasons)
    assert before == (series.current.blue_picks, series.current.red_picks)


def test_breakdown_and_reasons_identify_filled_and_enemy_tags():
    series = Series()
    series.pick("blue", "Ahri")
    series.pick("red", "Aatrox")
    result = explain_pick(series, "blue", "Ornn")
    breakdown = result["breakdown"]
    assert breakdown["power"] == 0.67
    assert breakdown["composition_fit_bonus"] == pytest.approx(0.18)
    assert breakdown["counter_bonus"] == pytest.approx(0.05)
    assert breakdown["flex_bonus"] == 0
    assert breakdown["spend_cost"] == series.spend_cost("Ornn")
    assert breakdown["spend_penalty"] == pytest.approx(0.1 * series.spend_cost("Ornn"))
    reasons = " ".join(result["reasons"])
    assert "fills missing engage, frontline, scaling" in reasons
    assert "enemy dive" in reasons and "frontline" in reasons
    assert "cheap to spend" in reasons
    assert explain_pick(series, "blue", "Jax")["breakdown"]["flex_bonus"] == 0.02


def test_shared_answer_tag_is_scored_once_but_explains_both_enemy_tags():
    series = Series()
    series.pick("red", "Aatrox")
    series.pick("red", "Rakan")
    result = explain_pick(series, "blue", "Braum")
    assert result["breakdown"]["counter_bonus"] == pytest.approx(0.10)
    reasons = " ".join(result["reasons"])
    assert "answers enemy dive with frontline, peel" in reasons
    assert "answers enemy engage with peel" in reasons


@pytest.mark.parametrize("count, expected", [(1, "spend warning"),
                                           (6, "consider role depth")])
def test_spend_reasons_cover_scarce_and_intermediate_depth(count, expected):
    pool = {str(i): Champion(str(i), ("top",), frozenset(), 0.5)
            for i in range(count)}
    result = explain_pick(Series(pool=pool), "blue", "0")
    assert expected in " ".join(result["reasons"])
    assert "later games" in " ".join(result["reasons"])
    if count == 6:
        assert "not cheap to spend" in " ".join(result["reasons"])


def test_locked_and_previously_banned_champions():
    series = Series()
    series.ban("blue", "Jax")
    for name in ["Aatrox", "Sejuani", "Ahri", "Kai'Sa", "Nautilus"]:
        series.pick("blue", name)
    for name in ["K'Sante", "Vi", "Azir", "Ashe", "Rakan"]:
        series.pick("red", name)
    series.finish_game()
    for side in ("blue", "red"):
        result = explain_pick(series, side, "Ahri")
        assert result["champion"] == "Ahri"
        assert result["legal"] is False
        assert "locked" in result["reason"]
        assert explain_pick(series, side, "Jax")["legal"] is True


def test_unknown_champion():
    result = explain_pick(Series(), "blue", "Not A Champion")
    assert result == {"champion": "Not A Champion", "legal": False,
                      "reason": "unknown champion: Not A Champion"}


@pytest.mark.parametrize("action", ["pick", "ban"])
def test_champion_already_used_in_current_draft(action):
    series = Series()
    getattr(series, action)("red", "Ahri")
    result = explain_pick(series, "blue", "Ahri")
    assert result["legal"] is False
    assert "already used" in result["reason"]


@pytest.mark.parametrize("side", ["blue", "red"])
def test_side_already_has_five_picks(side):
    series = Series()
    for name in ["Aatrox", "Sejuani", "Ahri", "Kai'Sa", "Nautilus"]:
        series.pick(side, name)
    result = explain_pick(series, side, "Jax")
    assert result["legal"] is False
    assert result["reason"] == f"{side} already has 5 picks"
    assert "unknown" in explain_pick(series, side, "Not A Champion")["reason"]