"""Pick and ban recommendations with plain reasoning.

Score = patch power prior
      + composition fit (tags our draft still lacks)
      + counter value (tags that answer the enemy draft)
      - fearless spend cost (saving scarce role depth for later games)
Every recommendation returns its reasons, so a coach can argue with it.
"""

from .champions import ROLES

# tag answers: if the enemy has the key tag, the value tags gain value
ANSWERS = {
    "dive": ["peel", "protect", "frontline"],
    "poke": ["engage", "dive"],
    "scaling": ["early", "pick"],
    "split": ["pick", "engage"],
    "engage": ["peel", "waveclear"],
}
# a balanced comp wants at least one of each
WANTED = ["engage", "frontline", "waveclear", "scaling"]


def _tags_of(series, names):
    tags = set()
    for n in names:
        tags.update(series.pool[n].tags)
    return tags


def _pick_context(series, side):
    ours = series.current.blue_picks if side == "blue" else series.current.red_picks
    theirs = series.current.red_picks if side == "blue" else series.current.blue_picks
    our_tags = _tags_of(series, ours)
    their_tags = _tags_of(series, theirs)
    missing = [t for t in WANTED if t not in our_tags]
    answer_tags = set()
    for t in their_tags:
        answer_tags.update(ANSWERS.get(t, []))
    return missing, answer_tags


def _score_pick(series, name, missing, answer_tags):
    champ = series.pool[name]
    reasons = [f"patch power {champ.power:.2f}"]
    score = champ.power
    fit = [t for t in missing if t in champ.tags]
    fit_bonus = 0.06 * len(fit)
    if fit:
        score += fit_bonus
        reasons.append("fills missing " + ", ".join(fit))
    counter = [t for t in answer_tags if t in champ.tags]
    counter_bonus = 0.05 * len(counter)
    if counter:
        score += counter_bonus
        reasons.append("answers their draft with " + ", ".join(counter))
    cost = series.spend_cost(name)
    penalty = 0.10 * cost
    score -= penalty
    if cost >= 0.5:
        reasons.append(
            f"spend warning: scarce role depth, cost {cost} for later games")
    elif cost <= 0.25:
        reasons.append("cheap to spend, role depth is healthy")
    flex_bonus = 0.0
    if "flex" in champ.tags:
        flex_bonus = 0.02
        score += flex_bonus
        reasons.append("flex pick, hides our lane assignment")
    breakdown = {
        "power": champ.power,
        "composition_fit_bonus": fit_bonus,
        "counter_bonus": counter_bonus,
        "flex_bonus": flex_bonus,
        "spend_cost": cost,
        "spend_penalty": penalty,
        "total_score": round(score, 3),
    }
    return breakdown, reasons


def recommend_pick(series, side, role=None, top=5):
    missing, answer_tags = _pick_context(series, side)

    scored = []
    for name in series.available():
        champ = series.pool[name]
        if role and role not in champ.roles:
            continue
        breakdown, reasons = _score_pick(series, name, missing, answer_tags)
        scored.append((breakdown["total_score"], name, reasons))
    scored.sort(reverse=True)
    return scored[:top]


def recommend_ban(series, side, top=5):
    """Ban what hurts most: strong, fits their likely comp, and cheap for
    them to spend. Banning a fearless locked champion is illegal and the
    engine already excludes it."""
    theirs = series.current.red_picks if side == "blue" else series.current.blue_picks
    their_tags = _tags_of(series, theirs)
    scored = []
    for name in series.available():
        champ = series.pool[name]
        reasons = [f"patch power {champ.power:.2f}"]
        score = champ.power
        synergy = [t for t in champ.tags if t in their_tags]
        if synergy:
            score += 0.05 * len(synergy)
            reasons.append("synergises with their picks: " + ", ".join(synergy))
        if "flex" in champ.tags:
            score += 0.03
            reasons.append("flex threat, hard to draft around")
        scored.append((round(score, 3), name, reasons))
    scored.sort(reverse=True)
    return scored[:top]


def series_plan(series, side="blue"):
    """One screen summary a coach reads between games."""
    lines = []
    lines.append(
        f"Game {len(series.games) + 1} of best of {series.best_of}. "
        f"Fearless locked: {len(series.fearless_locked())} champions.")
    by_role = series.available_by_role()
    for role in ROLES:
        names = by_role[role]
        lines.append(f"{role}: {len(names)} left ({', '.join(names[:4])})")
    for w in series.role_depth_warning():
        lines.append("WARNING " + w)
    lines.append("Top pick suggestions:")
    for score, name, reasons in recommend_pick(series, side, top=3):
        lines.append(f"  {name} ({score}): " + "; ".join(reasons))
    lines.append("Top ban suggestions:")
    for score, name, reasons in recommend_ban(series, side, top=3):
        lines.append(f"  {name} ({score}): " + "; ".join(reasons))
    return "\n".join(lines)
