"""Explain pick legality and the components of a recommendation."""

from .engine import IllegalDraft
from .recommend import ANSWERS, _pick_context, _score_pick, _tags_of


def explain_pick(series, side, name):
    """Return legality and either a refusal reason or a score breakdown and reasons.

    The breakdown total is rounded to three decimals, as in recommend_pick.
    """
    try:
        series._check(name)
        picks = series.current.blue_picks if side == "blue" else series.current.red_picks
        if len(picks) >= 5:
            raise IllegalDraft(f"{side} already has 5 picks")
    except IllegalDraft as exc:
        return {"champion": name, "legal": False, "reason": str(exc)}

    missing, answer_tags = _pick_context(series, side)
    breakdown, reasons = _score_pick(series, name, missing, answer_tags)
    theirs = series.current.red_picks if side == "blue" else series.current.blue_picks
    their_tags = _tags_of(series, theirs)
    champ_tags = series.pool[name].tags
    for tag in sorted(their_tags):
        answers = sorted(champ_tags.intersection(ANSWERS.get(tag, [])))
        if answers:
            reasons.append(f"answers enemy {tag} with " + ", ".join(answers))
    if 0.25 < breakdown["spend_cost"] < 0.5:
        reasons.append(
            f"not cheap to spend, cost {breakdown['spend_cost']}; "
            "consider role depth for later games")
    return {"champion": name, "legal": True, "breakdown": breakdown,
            "reasons": reasons}