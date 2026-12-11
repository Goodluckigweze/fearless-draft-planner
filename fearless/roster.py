"""Full roster pool: Data Dragon names plus curated roles.

Riot Data Dragon publishes champion names and class tags but not lane
roles, so roles for champions outside the seed pool are curated here
from pro play usage. Draft tags are derived from the Data Dragon class
tags with the mapping below, and power is a neutral prior of 0.57 that
a coach edits to encode scouting. Seed champions keep their curated
roles, tags and power. Nothing here calls the network: the roster is
read from the cached file in data/, fetched explicitly by
scripts/refresh_roster.py.
"""

import json
import os

from .champions import POOL, Champion

CACHE_PATH = os.path.join(os.path.dirname(__file__), "..", "data",
                          "ddragon_champion.json")

NEUTRAL_POWER = 0.57

# Data Dragon class tag -> draft tags used by the recommender
CLASS_TAGS = {
    "Tank": ["frontline", "engage"],
    "Fighter": ["dive"],
    "Assassin": ["pick", "dive"],
    "Mage": ["waveclear", "poke"],
    "Marksman": ["scaling"],
    "Support": ["peel", "protect"],
}

# Curated lane roles for every champion outside the seed pool.
ROLES_EXTRA = {
    "Akshan": ("mid", "adc"), "Amumu": ("jungle", "support"),
    "Anivia": ("mid",), "Annie": ("mid", "support"),
    "Aphelios": ("adc",), "Aurelion Sol": ("mid",),
    "Bard": ("support",), "Bel'Veth": ("jungle",),
    "Blitzcrank": ("support",), "Brand": ("support", "mid"),
    "Briar": ("jungle",), "Cassiopeia": ("mid", "adc"),
    "Cho'Gath": ("top", "mid"), "Darius": ("top",),
    "Diana": ("jungle", "mid"), "Dr. Mundo": ("top", "jungle"),
    "Draven": ("adc",), "Ekko": ("jungle", "mid"),
    "Elise": ("jungle",), "Evelynn": ("jungle",),
    "Fiddlesticks": ("jungle", "support"), "Fiora": ("top",),
    "Fizz": ("mid",), "Galio": ("mid", "support"),
    "Gangplank": ("top",), "Garen": ("top",),
    "Gragas": ("jungle", "top"), "Graves": ("jungle",),
    "Gwen": ("top", "jungle"), "Hecarim": ("jungle",),
    "Heimerdinger": ("mid", "top"), "Hwei": ("mid", "support"),
    "Illaoi": ("top",), "Irelia": ("top", "mid"),
    "Ivern": ("jungle",), "Janna": ("support",),
    "Jarvan IV": ("jungle",), "Jayce": ("top", "mid"),
    "Jhin": ("adc",), "Kalista": ("adc",),
    "Karthus": ("jungle", "mid"), "Kassadin": ("mid",),
    "Katarina": ("mid",), "Kayle": ("top", "mid"),
    "Kayn": ("jungle",), "Kennen": ("top",),
    "Kha'Zix": ("jungle",), "Kled": ("top",),
    "Kog'Maw": ("adc",), "LeBlanc": ("mid",),
    "Lillia": ("jungle",), "Lissandra": ("mid",),
    "Locke": ("mid",), "Lux": ("support", "mid"),
    "Malphite": ("top",), "Malzahar": ("mid",),
    "Maokai": ("support", "jungle"), "Master Yi": ("jungle",),
    "Mel": ("mid", "support"), "Mordekaiser": ("top",),
    "Morgana": ("support", "mid"), "Naafiri": ("jungle", "mid"),
    "Nami": ("support",), "Nasus": ("top",),
    "Nidalee": ("jungle",), "Nilah": ("adc",),
    "Nunu & Willump": ("jungle",), "Olaf": ("jungle", "top"),
    "Poppy": ("jungle", "top"), "Pyke": ("support",),
    "Qiyana": ("jungle", "mid"), "Quinn": ("top", "adc"),
    "Rammus": ("jungle",), "Rek'Sai": ("jungle",),
    "Rell": ("support", "jungle"), "Rengar": ("jungle", "top"),
    "Riven": ("top",), "Ryze": ("mid",),
    "Samira": ("adc",), "Senna": ("adc", "support"),
    "Seraphine": ("support", "mid"), "Sett": ("top", "support"),
    "Shaco": ("jungle",), "Shen": ("top", "support"),
    "Shyvana": ("jungle",), "Singed": ("top",),
    "Sion": ("top",), "Skarner": ("jungle", "top"),
    "Smolder": ("adc", "mid"), "Sona": ("support",),
    "Soraka": ("support",), "Swain": ("mid", "support"),
    "Syndra": ("mid",), "Tahm Kench": ("support", "top"),
    "Talon": ("mid", "jungle"), "Taric": ("support",),
    "Teemo": ("top",), "Thresh": ("support",),
    "Tristana": ("adc", "mid"), "Tryndamere": ("top",),
    "Twisted Fate": ("mid",), "Twitch": ("adc",),
    "Udyr": ("jungle", "top"), "Urgot": ("top",),
    "Vayne": ("adc", "top"), "Veigar": ("mid",),
    "Vel'Koz": ("support", "mid"), "Vex": ("mid",),
    "Viego": ("jungle",), "Vladimir": ("mid", "top"),
    "Volibear": ("jungle", "top"), "Warwick": ("jungle", "top"),
    "Wukong": ("jungle", "top"), "Xayah": ("adc",),
    "Xerath": ("mid", "support"), "Yasuo": ("mid", "top"),
    "Yorick": ("top",), "Yunara": ("adc",),
    "Yuumi": ("support",), "Zaahen": ("top", "jungle"),
    "Zac": ("jungle",), "Zed": ("mid",),
    "Zilean": ("support", "mid"), "Zoe": ("mid",),
    "Zyra": ("support",),
}


def _derived_tags(class_tags, roles):
    tags = set()
    for ct in class_tags:
        tags.update(CLASS_TAGS.get(ct, []))
    if len(roles) > 1:
        tags.add("flex")
    return frozenset(tags)


def load_full_pool(cache_path=CACHE_PATH):
    """Seed pool plus every other Data Dragon champion from the cache.
    Falls back to the seed pool alone if the cache is missing, so the
    engine always runs offline."""
    pool = dict(POOL)
    try:
        with open(cache_path) as fh:
            cache = json.load(fh)
    except (OSError, ValueError):
        return pool
    for entry in cache["data"].values():
        name = entry["name"]
        if name in pool:
            continue
        roles = ROLES_EXTRA.get(name, ("mid",))
        pool[name] = Champion(
            name=name, roles=tuple(roles),
            tags=_derived_tags(entry.get("tags", []), roles),
            power=NEUTRAL_POWER)
    return pool
