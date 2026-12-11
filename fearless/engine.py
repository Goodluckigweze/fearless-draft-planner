"""Fearless Draft series engine.

Fearless rules modelled (as used in pro play): within a series, any
champion picked by either team in an earlier game is unavailable to both
teams for the rest of the series. Bans do not carry over. Each game is a
standard draft: 5 bans and 5 picks per team, no champion twice in a game.

The engine enforces legality, tracks series state, and answers the coach
questions: what is still available, what does the pool look like by role
in game N, and when does a role run dry if we keep spending champions.
"""

from dataclasses import dataclass, field

from .champions import POOL, ROLES


class IllegalDraft(Exception):
    pass


@dataclass
class GameDraft:
    blue_picks: list = field(default_factory=list)
    red_picks: list = field(default_factory=list)
    blue_bans: list = field(default_factory=list)
    red_bans: list = field(default_factory=list)

    def all_used(self):
        return set(self.blue_picks + self.red_picks +
                   self.blue_bans + self.red_bans)

    def complete(self):
        return len(self.blue_picks) == 5 and len(self.red_picks) == 5


class Series:
    def __init__(self, best_of=5, pool=None):
        if best_of not in (1, 3, 5):
            raise ValueError("best_of must be 1, 3 or 5")
        self.best_of = best_of
        self.pool = pool or POOL
        self.games = []          # completed GameDraft list
        self.current = GameDraft()

    # -- fearless state -------------------------------------------------
    def fearless_locked(self):
        """Champions picked in earlier games: unavailable to both teams."""
        locked = set()
        for g in self.games:
            locked.update(g.blue_picks)
            locked.update(g.red_picks)
        return locked

    def available(self):
        return sorted(set(self.pool) - self.fearless_locked()
                      - self.current.all_used())

    def available_by_role(self):
        out = {r: [] for r in ROLES}
        for name in self.available():
            for role in self.pool[name].roles:
                out[role].append(name)
        return out

    # -- draft actions --------------------------------------------------
    def _check(self, name):
        if name not in self.pool:
            raise IllegalDraft(f"unknown champion: {name}")
        if name in self.fearless_locked():
            raise IllegalDraft(
                f"{name} was picked in an earlier game and is fearless locked")
        if name in self.current.all_used():
            raise IllegalDraft(f"{name} already used in this draft")

    def pick(self, side, name):
        self._check(name)
        picks = self.current.blue_picks if side == "blue" else self.current.red_picks
        if len(picks) >= 5:
            raise IllegalDraft(f"{side} already has 5 picks")
        picks.append(name)

    def ban(self, side, name):
        self._check(name)
        bans = self.current.blue_bans if side == "blue" else self.current.red_bans
        if len(bans) >= 5:
            raise IllegalDraft(f"{side} already has 5 bans")
        bans.append(name)

    def finish_game(self):
        if not self.current.complete():
            raise IllegalDraft("both teams need 5 picks to finish a game")
        self.games.append(self.current)
        self.current = GameDraft()
        return len(self.games)

    # -- series planning ------------------------------------------------
    def games_remaining(self):
        return self.best_of - len(self.games)

    def role_depth_warning(self, min_depth=2):
        """Roles where the remaining pool cannot cover the games left.
        Each game spends up to 2 champions per role (one per team), so a
        role needs depth >= 2 * games_remaining to never run dry, and at
        least games_remaining for our own picks alone."""
        warnings = []
        by_role = self.available_by_role()
        left = self.games_remaining()
        for role in ROLES:
            depth = len(by_role[role])
            if depth < left:
                warnings.append(
                    f"{role}: only {depth} champions left for {left} games, "
                    f"our own picks alone will run dry")
            elif depth < 2 * left:
                warnings.append(
                    f"{role}: {depth} champions left for {left} games, "
                    f"thin if the opponent spends the same role")
        return warnings

    def spend_cost(self, name):
        """Opportunity cost of picking name now: how scarce its roles are
        for the rest of the series. High cost means save it for later."""
        champ = self.pool[name]
        by_role = self.available_by_role()
        left = max(self.games_remaining(), 1)
        costs = []
        for role in champ.roles:
            depth = len(by_role[role])
            # scarcity of the role pool itself: rises as depth falls,
            # independent of games left, so saving a scarce pick is
            # always priced higher late in a series
            costs.append(2.0 / (depth + 1))
        return round(min(costs), 3)
