"""
backend/src/leadmatch/routes/settings_routes.py :: Settings configuration, dynamic weights update, and reset.
"""

from __future__ import annotations

from fastapi import APIRouter, Request
from leadmatch.schemas import Settings
from leadmatch.data_loader import save_settings
from leadmatch.config import settings as app_cfg

router = APIRouter(prefix="/settings", tags=["Settings"])


@router.get("", response_model=Settings)
def get_current_settings(request: Request) -> Settings:
    """Retrieve active weights, thresholds, and execution settings."""
    return request.app.state.settings


@router.put("", response_model=Settings)
def update_current_settings(new_settings: Settings, request: Request) -> Settings:
    """Update weights and thresholds and persist to settings.json."""
    request.app.state.settings = new_settings
    save_settings(new_settings, app_cfg.data_dir)
    return new_settings


@router.post("/reset", response_model=Settings)
def reset_settings(request: Request) -> Settings:
    """Restore default settings values."""
    default_settings = Settings()
    request.app.state.settings = default_settings
    save_settings(default_settings, app_cfg.data_dir)
    return default_settings

