"""EVVERSE Analytics Package
Provides engineering session calculations, session comparison, and PDF report generation.
"""
from analytics.services import (
    compute_session_analytics,
    compare_sessions,
    evaluate_ai_predictions,
    get_analytics_overview,
    get_energy_trends,
    get_thermal_analysis
)

__all__ = [
    "compute_session_analytics",
    "compare_sessions",
    "evaluate_ai_predictions",
    "get_analytics_overview",
    "get_energy_trends",
    "get_thermal_analysis",
]
