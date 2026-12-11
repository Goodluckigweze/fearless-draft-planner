"""Fearless Draft series planner core."""
from .engine import Series, GameDraft, IllegalDraft
from .recommend import recommend_pick, recommend_ban, series_plan
from .explain import explain_pick
from .export import export_series_plan
from .persistence import save_series, load_series
from .depth import pool_depth
from .profiles import ProfileCacheError, load_profiles
from .matchups import counter_score, synergy_score, top_counters, top_synergies
from .analytics import forecast_series
