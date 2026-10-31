"""
backend/src/leadmatch/data_loader.py :: Load and persist JSON files for customers, products, settings, and outputs.

Files on Disk ──► JSON Serialization / Deserialization ──► Pydantic Objects
"""

from __future__ import annotations

import json
from pathlib import Path
from leadmatch.schemas import Customer, Plan, Settings, CustomerAnalysis


def load_customers(data_dir: Path) -> list[Customer]:
    """Load and parse customers from customers.json."""
    customers_path = data_dir / "customers.json"
    if not customers_path.exists():
        raise FileNotFoundError(f"Customers file not found: {customers_path}")
    with open(customers_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [Customer.model_validate(c) for c in data]


def load_products(data_dir: Path) -> list[Plan]:
    """Load and parse product plans from products.json."""
    products_path = data_dir / "products.json"
    if not products_path.exists():
        raise FileNotFoundError(f"Products file not found: {products_path}")
    with open(products_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [Plan.model_validate(p) for p in data]


def load_settings(data_dir: Path) -> Settings:
    """Load application settings from settings.json."""
    settings_path = data_dir / "settings.json"
    if not settings_path.exists():
        raise FileNotFoundError(f"Settings file not found: {settings_path}")
    with open(settings_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return Settings.model_validate(data)


def save_settings(settings: Settings, data_dir: Path) -> None:
    """Persist updated settings to settings.json."""
    data_dir.mkdir(parents=True, exist_ok=True)
    settings_path = data_dir / "settings.json"
    with open(settings_path, "w", encoding="utf-8") as f:
        json.dump(settings.model_dump(), f, indent=2)


def save_analysis_results(results: list[CustomerAnalysis], outputs_dir: Path) -> None:
    """Persist full customer analyses to outputs/analysis_results.json."""
    outputs_dir.mkdir(parents=True, exist_ok=True)
    results_path = outputs_dir / "analysis_results.json"
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump([r.model_dump() for r in results], f, indent=2)


def load_analysis_results(outputs_dir: Path) -> list[CustomerAnalysis] | None:
    """Load previously saved analysis results if they exist."""
    results_path = outputs_dir / "analysis_results.json"
    if not results_path.exists():
        return None
    with open(results_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [CustomerAnalysis.model_validate(r) for r in data]

