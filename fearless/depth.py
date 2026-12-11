"""Role pool depth data for series planning and visualisation."""

from .champions import ROLES


def pool_depth(series):
    """Return depth by role, with ties in champion power sorted by name.

    Available champions exclude those used in the current draft. Locked
    champions are picks from earlier games only. A completed series has
    no remaining depth requirement and is therefore healthy.
    """
    available = series.available_by_role()
    locked = series.fearless_locked().intersection(series.pool)
    games_remaining = max(series.games_remaining(), 0)
    depths = []

    for role in ROLES:
        names = available[role]
        count = len(names)
        locked_count = sum(role in series.pool[name].roles for name in locked)
        if count < games_remaining:
            status = "dry"
        elif count < 2 * games_remaining:
            status = "thin"
        else:
            status = "healthy"
        total = count + locked_count
        top = sorted(names, key=lambda name: (-series.pool[name].power, name))[:3]
        depths.append({
            "role": role,
            "available": count,
            "locked": locked_count,
            "games_remaining": games_remaining,
            "status": status,
            "bar_fraction": count / total if total else 0,
            "top_champions": top,
        })

    return depths