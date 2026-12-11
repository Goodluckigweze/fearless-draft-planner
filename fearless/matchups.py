"""Offline matchup heuristics derived from tags and Data Dragon profile fields.

These are not pro match statistics or GRID data, and make no network calls.
They are rough draft prompts, not predictions: profile damage and scaling are
labels derived from base data, range ignores abilities, and base armor and
spellblock are compared without modeling items, levels, or actual damage.

Counter scores start at 0.50. Range advantage changes the score by 0.08;
the target's lower base resistance for the attacker's damage label changes it
by 0.08 when the two resistances differ by more than 5. Each enemy tag
answered by at least one of the attacker's tags adds 0.04, and each attacker
tag answered by the enemy subtracts 0.04, using recommend.ANSWERS. An early
versus late growth label adds 0.04, and the reverse subtracts 0.04.

Synergy scores start at 0.30. Each of protection with scaling, engage with
dive, and frontline with poke adds 0.12. Opposite physical and magic damage
labels add 0.10; a mixed and a non-mixed label add 0.05. A melee and ranged
pair adds 0.08, and being assignable to different profile roles adds 0.05.
All scores are rounded to two decimals and capped to the 0 to 1 range; every
applied contribution, including any cap, is included in the reasons.
"""

from .profiles import load_profiles
from .recommend import ANSWERS


def _profile(profiles, name):
    try:
        return profiles[name]
    except KeyError:
        raise ValueError(f"Unknown champion: {name}") from None


def _finish(score, reasons):
    if score < 0 or score > 1:
        reasons.append("Score capped to the 0 to 1 range")
    return round(max(0.0, min(1.0, score)), 2), reasons


def _answers(attacker_tags, target_tags):
    return [(tag, sorted(attacker_tags.intersection(ANSWERS[tag])))
            for tag in sorted(target_tags.intersection(ANSWERS))
            if attacker_tags.intersection(ANSWERS[tag])]


def counter_score(champion, opponent, profiles=None):
    """Return (score, reasons) for champion against opponent.

    Names must match profile keys. Pass a load_profiles() mapping to reuse it;
    otherwise profiles are loaded from the local cache on demand.
    """
    profiles = load_profiles() if profiles is None else profiles
    ours = _profile(profiles, champion)
    theirs = _profile(profiles, opponent)
    score = 0.50
    reasons = ["Neutral counter starting point (0.50)"]

    if ours["range_class"] != theirs["range_class"]:
        delta = 0.08 if ours["range_class"] == "ranged" else -0.08
        score += delta
        reasons.append(f"{champion} is {ours['range_class']} and {opponent} is "
                       f"{theirs['range_class']} in base attack range ({delta:+.2f})")

    damage = ours["damage_type"]
    stats = theirs["stats"]
    if damage in ("physical", "magic"):
        resistance = "armor" if damage == "physical" else "spellblock"
        other = "spellblock" if damage == "physical" else "armor"
        difference = stats[other] - stats[resistance]
        if abs(difference) > 5:
            delta = 0.08 if difference > 0 else -0.08
            score += delta
            reasons.append(f"{champion}'s {damage} label meets {opponent}'s "
                           f"base {resistance} {stats[resistance]:g} versus "
                           f"{other} {stats[other]:g} ({delta:+.2f})")

    for tag, answers in _answers(ours["tags"], theirs["tags"]):
        score += 0.04
        reasons.append(f"{champion}'s {', '.join(answers)} answers "
                       f"{opponent}'s {tag} tag (+0.04)")
    for tag, answers in _answers(theirs["tags"], ours["tags"]):
        score -= 0.04
        reasons.append(f"{opponent}'s {', '.join(answers)} answers "
                       f"{champion}'s {tag} tag (-0.04)")

    labels = (ours["scaling"], theirs["scaling"])
    if labels in (("early", "late"), ("late", "early")):
        delta = 0.04 if labels[0] == "early" else -0.04
        score += delta
        reasons.append(f"Growth-derived scaling labels are {labels[0]} for "
                       f"{champion} and {labels[1]} for {opponent} ({delta:+.2f})")
    return _finish(score, reasons)


def synergy_score(champion, ally, profiles=None):
    """Return (score, reasons) for two allies, independent of their order.

    Names must match profile keys. Pass a load_profiles() mapping to reuse it;
    otherwise profiles are loaded from the local cache on demand.
    """
    profiles = load_profiles() if profiles is None else profiles
    first = _profile(profiles, champion)
    second = _profile(profiles, ally)
    score = 0.30
    reasons = ["Neutral synergy starting point (0.30)"]
    tags1, tags2 = first["tags"], second["tags"]
    pairs = [({"peel", "protect"}, {"scaling"}, "protection and scaling"),
             ({"engage"}, {"dive"}, "engage and dive"),
             ({"frontline"}, {"poke"}, "frontline and poke")]
    for left, right, description in pairs:
        directions = sorted(((champion, tags1, ally, tags2),
                             (ally, tags2, champion, tags1)),
                            key=lambda direction: direction[0])
        for left_name, left_tags, right_name, right_tags in directions:
            left_matches = sorted(left_tags.intersection(left))
            right_matches = sorted(right_tags.intersection(right))
            if left_matches and right_matches:
                score += 0.12
                reasons.append(f"Complementary {description} tags: {left_name} "
                               f"has {', '.join(left_matches)}, {right_name} has "
                               f"{', '.join(right_matches)} (+0.12)")
                break

    damage = {first["damage_type"], second["damage_type"]}
    if damage == {"physical", "magic"}:
        score += 0.10
        reasons.append("Physical and magic damage labels diversify the pair (+0.10)")
    elif "mixed" in damage and len(damage) == 2:
        score += 0.05
        reasons.append("Mixed and single-type damage labels diversify the pair (+0.05)")
    if first["range_class"] != second["range_class"]:
        score += 0.08
        reasons.append("Melee and ranged base attack ranges diversify the pair (+0.08)")
    if any(a != b for a in first["roles"] for b in second["roles"]):
        score += 0.05
        reasons.append("Profile roles allow different assignments (+0.05)")
    return _finish(score, reasons)


def _top_matches(champion, pool, locked, top, profiles, score_pair):
    if isinstance(top, bool) or not isinstance(top, int) or top < 0:
        raise ValueError("top must be a nonnegative integer")
    profiles = load_profiles() if profiles is None else profiles
    _profile(profiles, champion)
    candidates = set(pool) - set(locked) - {champion}
    scored = []
    for name in sorted(candidates):
        score, reasons = score_pair(name, champion, profiles)
        scored.append((score, name, reasons))
    scored.sort(key=lambda result: (-result[0], result[1]))
    return scored[:top]


def top_counters(champion, pool, locked=(), top=5, profiles=None):
    """Rank pool names against champion as (score, name, reasons) tuples.

    Exclude champion and Fearless locked names. Ties are alphabetical, and
    top must be a nonnegative integer. A mapping pool is treated as its keys.
    """
    return _top_matches(champion, pool, locked, top, profiles, counter_score)


def top_synergies(champion, pool, locked=(), top=5, profiles=None):
    """Rank pool names with champion, with the same rules as top_counters."""
    return _top_matches(champion, pool, locked, top, profiles, synergy_score)