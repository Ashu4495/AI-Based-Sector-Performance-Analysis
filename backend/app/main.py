"""
MarketPulse AI FastAPI Application Entrypoint.
Exposes REST API endpoints serving sector leaderboard, details, forecasts, health classifications, and backtests.
"""

from contextlib import asynccontextmanager
from pathlib import Path
import threading
from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.app.api.routes_backtest import router as backtest_router
from backend.app.api.routes_forecast import router as forecast_router
from backend.app.api.routes_health import router as health_router
from backend.app.api.routes_sectors import router as sectors_router
from backend.app.core.logging import logger
from backend.app.data.refresh import (
    get_refresh_status,
    is_feature_store_stale,
    refresh_live_market_data,
)
from backend.app.models.explain import get_tree_explainer
from backend.app.models.train_classifier import load_classifier_model
from backend.app.models.train_forecast import load_forecast_model


_stop_event = threading.Event()


def _daily_refresh_loop(interval_seconds: int = 3600):
    """Background loop that checks hourly and refreshes live yfinance data daily as markets update."""
    while not _stop_event.is_set():
        try:
            if is_feature_store_stale(max_age_days=3):
                logger.info("Scheduled daily check: refreshing live market data from yfinance...")
                refresh_live_market_data(retrain_models=False)
        except Exception as e:
            logger.warning(f"Scheduled daily market refresh error: {str(e)}")
        _stop_event.wait(interval_seconds)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Preloads model artifacts and keeps market data updated daily from yfinance."""
    logger.info("Starting MarketPulse AI API server...")
    _stop_event.clear()
    try:
        threading.Thread(
            target=_daily_refresh_loop,
            kwargs={"interval_seconds": 3600},
            daemon=True,
        ).start()
        logger.info("Pre-loading ML model artifacts into memory...")
        load_forecast_model()
        load_classifier_model()
        get_tree_explainer()
        logger.info("All model artifacts preloaded successfully.")
    except Exception as e:
        logger.warning(f"Note on startup artifact pre-loading: {str(e)}")
    yield
    _stop_event.set()
    logger.info("Shutting down MarketPulse AI API server...")


app = FastAPI(
    title="MarketPulse AI API",
    description="AI-Driven NSE Sector Performance Analysis & Health Classification API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for local frontend dev & production deployments
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.method} {request.url.path}: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred while processing market analysis data."}
    )


# Health check endpoint
@app.get("/healthcheck", tags=["System"])
def healthcheck():
    return {"status": "healthy", "service": "MarketPulse AI Backend API"}


@app.post("/refresh", tags=["System"])
def trigger_live_refresh(retrain: bool = Query(False, description="Also retrain ML models and backtest after fetching")):
    """Fetches fresh market data from yfinance, cleans/aligns it, and rebuilds the feature store."""
    try:
        return refresh_live_market_data(retrain_models=retrain)
    except Exception as e:
        return JSONResponse(status_code=503, content={"detail": f"Live market refresh failed: {str(e)}"})


@app.get("/refresh/status", tags=["System"])
def refresh_status():
    """Returns metadata about the latest market data refresh."""
    return get_refresh_status()


# Include Routers
app.include_router(sectors_router)
app.include_router(forecast_router)
app.include_router(health_router)
app.include_router(backtest_router)

# Serve built React frontend in single-service production deployments (e.g. Railway)
FRONTEND_DIST_DIR = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if FRONTEND_DIST_DIR.exists():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str):
        candidate = FRONTEND_DIST_DIR / full_path
        if full_path and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(FRONTEND_DIST_DIR / "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
