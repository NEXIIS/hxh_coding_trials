"""
HxH Coding Trials - Engine Package

Data-driven trial definitions loaded from TOML files.
"""

from . import auth, db, doc_currency, github_projects, projects, repositories
from .loader import get_trial_type, get_validation_hint, load_all_trials, load_levels, load_trial

__all__ = [
    "auth",
    "db",
    "doc_currency",
    "get_trial_type",
    "get_validation_hint",
    "github_projects",
    "load_all_trials",
    "load_levels",
    "load_trial",
    "projects",
    "repositories",
]