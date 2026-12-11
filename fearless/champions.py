"""Champion pool. Hand curated seed set of real champions with roles and
draft tags. Full pool loads from Riot Data Dragon (free, public, no key)
via data.py; this seed keeps the engine runnable and testable offline.
Tags drive recommendation reasoning: engage, poke, scaling, early, split,
frontline, peel, pick, waveclear, dive, protect, flex (multi role)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Champion:
    name: str
    roles: tuple
    tags: frozenset
    power: float  # 0..1 current patch strength prior, editable by coach


def _c(name, roles, tags, power):
    return Champion(name, tuple(roles), frozenset(tags), power)


SEED_POOL = [
    _c("Aatrox", ["top"], ["dive", "scaling"], 0.72),
    _c("Renekton", ["top"], ["early", "dive"], 0.64),
    _c("K'Sante", ["top"], ["frontline", "peel"], 0.68),
    _c("Jax", ["top", "jungle"], ["split", "scaling", "flex"], 0.66),
    _c("Camille", ["top"], ["split", "pick"], 0.65),
    _c("Ornn", ["top"], ["frontline", "engage", "scaling"], 0.67),
    _c("Sejuani", ["jungle"], ["frontline", "engage"], 0.70),
    _c("Lee Sin", ["jungle"], ["early", "pick"], 0.63),
    _c("Vi", ["jungle"], ["dive", "pick"], 0.71),
    _c("Kindred", ["jungle"], ["scaling", "protect"], 0.60),
    _c("Azir", ["mid"], ["scaling", "waveclear", "peel"], 0.69),
    _c("Ahri", ["mid"], ["pick", "early"], 0.74),
    _c("Orianna", ["mid"], ["waveclear", "scaling", "protect"], 0.70),
    _c("Sylas", ["mid", "jungle"], ["dive", "flex"], 0.67),
    _c("Corki", ["mid", "adc"], ["poke", "scaling", "flex"], 0.62),
    _c("Kai'Sa", ["adc"], ["scaling", "dive"], 0.73),
    _c("Ashe", ["adc", "support"], ["pick", "early", "flex"], 0.68),
    _c("Jinx", ["adc"], ["scaling", "protect"], 0.66),
    _c("Ezreal", ["adc"], ["poke", "scaling"], 0.64),
    _c("Varus", ["adc"], ["poke", "early"], 0.65),
    _c("Nautilus", ["support"], ["engage", "frontline", "pick"], 0.72),
    _c("Lulu", ["support"], ["peel", "protect"], 0.67),
    _c("Rakan", ["support"], ["engage", "dive"], 0.70),
    _c("Renata Glasc", ["support"], ["peel", "protect", "waveclear"], 0.61),
    _c("Braum", ["support"], ["peel", "frontline"], 0.63),
    _c("Gnar", ["top"], ["frontline", "engage"], 0.62),
    _c("Rumble", ["top", "mid"], ["early", "waveclear", "flex"], 0.68),
    _c("Ambessa", ["top", "jungle"], ["dive", "flex"], 0.69),
    _c("Aurora", ["top", "mid"], ["pick", "flex"], 0.66),
    _c("Xin Zhao", ["jungle"], ["early", "dive"], 0.67),
    _c("Nocturne", ["jungle"], ["pick", "dive"], 0.65),
    _c("Pantheon", ["jungle", "support"], ["early", "pick", "flex"], 0.64),
    _c("Trundle", ["jungle", "top"], ["split", "frontline", "flex"], 0.61),
    _c("Taliyah", ["mid", "jungle"], ["waveclear", "pick", "flex"], 0.68),
    _c("Akali", ["mid", "top"], ["dive", "pick", "flex"], 0.63),
    _c("Viktor", ["mid"], ["scaling", "waveclear"], 0.67),
    _c("Yone", ["mid", "top"], ["dive", "scaling", "flex"], 0.65),
    _c("Ziggs", ["mid", "adc"], ["poke", "waveclear", "flex"], 0.64),
    _c("Lucian", ["adc"], ["early"], 0.66),
    _c("Miss Fortune", ["adc"], ["early", "waveclear"], 0.63),
    _c("Sivir", ["adc"], ["waveclear", "scaling"], 0.62),
    _c("Zeri", ["adc"], ["scaling", "protect"], 0.64),
    _c("Caitlyn", ["adc"], ["early", "poke"], 0.65),
    _c("Leona", ["support"], ["engage", "frontline"], 0.68),
    _c("Karma", ["support", "mid"], ["poke", "protect", "flex"], 0.64),
    _c("Milio", ["support"], ["peel", "protect"], 0.63),
    _c("Alistar", ["support"], ["engage", "peel", "frontline"], 0.65),
    _c("Neeko", ["support", "mid"], ["engage", "pick", "flex"], 0.66),
]

POOL = {c.name: c for c in SEED_POOL}
ROLES = ("top", "jungle", "mid", "adc", "support")
