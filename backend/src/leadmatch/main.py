"""
backend/src/leadmatch/main.py :: FastAPI application factory and startup lifecycle manager.

Lifespan Setup ──► Train Pipelines ──► Pre-compute Seed Analyses ──► Serve REST API
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from leadmatch.config import settings as app_cfg
from leadmatch.data_loader import (
    load_customers,
    load_products,
    load_settings,
    load_analysis_results,
)
from leadmatch.synthetic_data import (
    generate_synthetic_dataset,
    save_synthetic_data,
    load_synthetic_data,
)
from leadmatch.models import train_all_models
from leadmatch.analysis import analyze_all_customers

from leadmatch.routes.health import router as health_router
from leadmatch.routes.customers import router as customers_router
from leadmatch.routes.products import router as products_router
from leadmatch.routes.settings_routes import router as settings_router
from leadmatch.routes.analysis_routes import router as analysis_router
from leadmatch.routes.overview import router as overview_router
from leadmatch.routes.models_routes import router as models_router
from leadmatch.routes.downloads import router as downloads_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Execute startup warm-up: load catalogue, generate synthetic data, train models, and pre-run analysis."""
    print("Initializing LeadMatch AI backend...")

    # 1. Load domain datasets
    app.state.customers = load_customers(app_cfg.data_dir)
    app.state.products = load_products(app_cfg.data_dir)
    app.state.settings = load_settings(app_cfg.data_dir)
    print(f"Loaded {len(app.state.customers)} customers, {len(app.state.products)} plans.")

    # 2. Check / Generate Synthetic Training Data
    synth_path = app_cfg.data_dir / "synthetic_training_data.json"
    if not synth_path.exists():
        print("Generating synthetic training data (500 customers)...")
        synthetic_data = generate_synthetic_dataset(
            seed=app.state.settings.random_seed,
            size=app.state.settings.synthetic_training_size,
            products=app.state.products,
        )
        save_synthetic_data(synthetic_data, app_cfg.data_dir)
    else:
        print("Loading cached synthetic training data...")
        synthetic_data = load_synthetic_data(app_cfg.data_dir)

    # 3. Train ML Models
    print("Training ML pipelines (Logistic Regression, Random Forest, Decision Tree CART)...")
    model_manager = train_all_models(synthetic_data, seed=app.state.settings.random_seed)
    model_manager.save_metrics(app_cfg.outputs_dir)
    app.state.model_manager = model_manager
    print("Model pipelines trained and cached in memory.")

    # 4. Pre-run analysis for seeded customers
    print("Running initial analysis on seeded customers...")
    initial_analyses = analyze_all_customers(
        customers=app.state.customers,
        products=app.state.products,
        settings=app.state.settings,
        outputs_dir=app_cfg.outputs_dir,
        model_name=app.state.settings.default_model,
        model_manager=model_manager,
    )
    app.state.analysis_results = initial_analyses
    print("Initial analysis complete. LeadMatch AI is ready.")

    yield

    print("Shutting down LeadMatch AI backend.")


app = FastAPI(
    title="LeadMatch AI Backend",
    description="Intelligent insurance lead scoring, ICP suitability, and propensity ranking API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Safe structured error response handler."""
    return JSONResponse(
        status_code=500,
        content={"error": type(exc).__name__, "detail": str(exc)},
    )


# Register all modular API routers
app.include_router(health_router, prefix="/api")
app.include_router(customers_router, prefix="/api")
app.include_router(products_router, prefix="/api")
app.include_router(settings_router, prefix="/api")
app.include_router(analysis_router, prefix="/api")
app.include_router(overview_router, prefix="/api")
app.include_router(models_router, prefix="/api")
app.include_router(downloads_router, prefix="/api")
