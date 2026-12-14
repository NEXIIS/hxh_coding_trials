"""
HxH Coding Trials - Engine Package

Data-driven trial definitions loaded from TOML files.
"""

from .loader import get_trial_type, get_validation_hint, load_all_trials, load_levels, load_trial
from . import projects
from . import github_projects
from . import doc_currency
from . import auth
from . import db
from . import repositories

__all__ = [
    "get_trial_type",
    "get_validation_hint",
    "load_all_trials",
    "load_levels",
    "load_trial",
    "projects",
    "github_projects",
    "doc_currency",
    "auth",
    "db",
    "repositories",
]