"""
backend/src/leadmatch/config.py :: Application settings from environment or defaults.

Config ──► LeadMatchSettings ──► Runtime Paths & Seed
"""

from __future__ import annotations

from pathlib import Path
from pydantic_settings import BaseSettings


class LeadMatchSettings(BaseSettings):
    """Runtime configuration for LeadMatch AI backend."""

    data_dir: Path = Path(__file__).resolve().parent.parent.parent / "data"
    outputs_dir: Path = Path(__file__).resolve().parent.parent.parent / "outputs"
    random_seed: int = 42

    model_config = {"env_prefix": "LEADMATCH_"}


settings = LeadMatchSettings()

