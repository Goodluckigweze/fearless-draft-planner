"""Validated offline champion profiles from the cached Data Dragon roster.

Derived labels are rough descriptions of the published numbers, not actual
damage breakdowns or predictions of a champion's in-game power curve:

* Damage is physical or magic according to the larger info rating, and mixed
  when the ratings tie.
* Attack range at most 300 is melee; a larger range is ranged. This uses the
  published base range and does not model transformations or abilities.
* Scaling compares four per-level growth values with fixed reference values:
  hp / 100 + armor / 4 + spellblock / 1.5 + attackspeed / 3. A sum below
  3.5 is early, above 4.5 is late, and the rest is even. Attack speed growth
  is a percentage in Data Dragon. Attack damage growth is retained in the
  profile but excluded from this heuristic because the current cache reports
  zero for every champion. Ability, item and pro-play scaling are not modeled.
"""

import json

from .champions import POOL
from .roster import CACHE_PATH, CLASS_TAGS, ROLES_EXTRA, load_full_pool


class ProfileCacheError(ValueError):
    """The Data Dragon cache cannot supply complete, valid profiles."""


INFO_FIELDS = ("attack", "defense", "magic", "difficulty")
STAT_LIMITS = {
    "hp": (1, 5000),
    "hpperlevel": (0, 500),
    "armor": (0, 1000),
    "armorperlevel": (0, 30),
    "spellblock": (0, 1000),
    "spellblockperlevel": (0, 30),
    "attackrange": (1, 5000),
    "attackdamage": (0, 500),
    "attackdamageperlevel": (0, 30),
    "attackspeed": (0.01, 5),
    "attackspeedperlevel": (0, 30),
}


def _number(fields, field, low, high, context, integer=False):
    value = fields.get(field)
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not low <= value <= high
            or (integer and not isinstance(value, int))):
        raise ProfileCacheError(f"Invalid Data Dragon cache: {context}.{field}")
    return value


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProfileCacheError(f"Invalid Data Dragon cache: duplicate key {key}")
        result[key] = value
    return result


def _profile(entry, champion):
    name = champion.name
    classes = entry.get("tags")
    if (not isinstance(classes, list) or not classes
            or any(not isinstance(tag, str) or tag not in CLASS_TAGS
                   for tag in classes)
            or len(set(classes)) != len(classes)):
        raise ProfileCacheError(f"Invalid Data Dragon cache: {name}.tags")
    partype = entry.get("partype")
    if not isinstance(partype, str):
        raise ProfileCacheError(f"Invalid Data Dragon cache: {name}.partype")
    info = entry.get("info")
    if not isinstance(info, dict):
        raise ProfileCacheError(f"Invalid Data Dragon cache: {name}.info")
    info = {field: _number(info, field, 0, 10, f"{name}.info", integer=True)
            for field in INFO_FIELDS}
    stats = entry.get("stats")
    if not isinstance(stats, dict):
        raise ProfileCacheError(f"Invalid Data Dragon cache: {name}.stats")
    stats = {field: _number(stats, field, low, high, f"{name}.stats")
             for field, (low, high) in STAT_LIMITS.items()}

    attack, magic = info["attack"], info["magic"]
    damage_type = ("physical" if attack > magic else
                   "magic" if magic > attack else "mixed")
    growth = (stats["hpperlevel"] / 100 + stats["armorperlevel"] / 4
              + stats["spellblockperlevel"] / 1.5
              + stats["attackspeedperlevel"] / 3)
    scaling = "early" if growth < 3.5 else "late" if growth > 4.5 else "even"
    return {
        "name": name,
        "roles": champion.roles,
        "tags": champion.tags,
        "class_tags": tuple(classes),
        "info": info,
        "partype": partype,
        "stats": stats,
        "damage_type": damage_type,
        "range_class": "melee" if stats["attackrange"] <= 300 else "ranged",
        "scaling": scaling,
    }


def load_profiles(cache_path=CACHE_PATH):
    """Return profiles keyed by champion name, or raise ProfileCacheError.

    Unlike the roster loader, this function never falls back to the seed pool
    when the cache is missing or incomplete. Empty partype strings are kept:
    they are present in the official cached data for some champions.
    """
    try:
        with open(cache_path, encoding="utf-8") as fh:
            cache = json.load(fh, object_pairs_hook=_unique_keys)
    except ProfileCacheError:
        raise
    except (OSError, UnicodeError, ValueError) as exc:
        raise ProfileCacheError(
            f"Cannot read Data Dragon cache {cache_path}: {exc}") from exc

    if (not isinstance(cache, dict) or not isinstance(cache.get("data"), dict)
            or not cache["data"]):
        raise ProfileCacheError(
            "Invalid Data Dragon cache: data must be a nonempty object")
    entries = {}
    for entry in cache["data"].values():
        if (not isinstance(entry, dict) or not isinstance(entry.get("name"), str)
                or not entry["name"].strip()):
            raise ProfileCacheError(
                "Invalid Data Dragon cache: champion name is missing")
        name = entry["name"]
        if name in entries:
            raise ProfileCacheError(
                f"Invalid Data Dragon cache: duplicate champion {name}")
        entries[name] = entry

    missing = (set(POOL) | set(ROLES_EXTRA)) - entries.keys()
    if missing:
        raise ProfileCacheError("Invalid Data Dragon cache: missing roster champions: "
                                + ", ".join(sorted(missing)))
    try:
        roster = load_full_pool(cache_path)
    except (KeyError, TypeError, AttributeError) as exc:
        raise ProfileCacheError(
            f"Invalid Data Dragon cache while loading roster: {exc}") from exc
    if roster.keys() != entries.keys():
        raise ProfileCacheError("Invalid Data Dragon cache: roster does not match cache")
    return {name: _profile(entries[name], champion)
            for name, champion in roster.items()}