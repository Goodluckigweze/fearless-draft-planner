"""Plain-text series plans for sharing with a coach."""

from .champions import ROLES
from .recommend import recommend_ban, recommend_pick


def export_series_plan(series, side="blue"):
    """Render the current series and up to three suggestions for each action."""
    if side not in ("blue", "red"):
        raise ValueError("side must be blue or red")

    locked = sorted(series.fearless_locked())
    if series.games_remaining() > 0:
        heading = f"Game {len(series.games) + 1} of best of {series.best_of}"
    else:
        heading = f"Series complete: {len(series.games)} of {series.best_of} games played"
    lines = [heading, f"Planning for: {side}",
             f"Fearless locked ({len(locked)}): " + (", ".join(locked) or "none")]

    for team in ("blue", "red"):
        for action in ("picks", "bans"):
            names = getattr(series.current, f"{team}_{action}")
            lines.append(f"{team.title()} {action}: " + (", ".join(names) or "none"))

    lines.append("Available pool depth by role:")
    by_role = series.available_by_role()
    for role in ROLES:
        lines.append(f"  {role}: {len(by_role[role])}")
    warnings = series.role_depth_warning()
    lines.append("Depth warnings:")
    lines.extend(f"  WARNING {warning}" for warning in warnings)
    if not warnings:
        lines.append("  none")

    for action, recommend in (("pick", recommend_pick), ("ban", recommend_ban)):
        lines.append(f"Top {action} suggestions:")
        if series.games_remaining() <= 0:
            lines.append("  none (series complete)")
        elif len(getattr(series.current, f"{side}_{action}s")) >= 5:
            lines.append(f"  none ({side} already has 5 {action}s)")
        else:
            suggestions = recommend(series, side, top=3)
            if not suggestions:
                lines.append("  none available")
            for _, name, reasons in suggestions:
                lines.append(f"  {name}: " + "; ".join(reasons))
    return "\n".join(lines)