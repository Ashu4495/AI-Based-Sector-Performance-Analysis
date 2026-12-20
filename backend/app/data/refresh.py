"""
Live Market Data Refresh Pipeline for MarketPulse AI.
Fetches fresh OHLCV data from Yahoo Finance (yfinance), cleans/aligns across all
8 NSE sectors and NIFTY 50, rebuilds the feature store, and optionally retrains
models and recomputes the backtest.
"""

from datetime import datetime
import threading
from typing import Dict, Any

import pandas as pd

from backend.app.core.logging import logger
from backend.app.data.clean import clean_and_align_sectors
from backend.app.data.fetch import fetch_all_sectors
from backend.app.features.engineer import (
    FEATURES_CSV_PATH,
    FEATURES_PARQUET_PATH,
    build_full_feature_store,
)

_refresh_lock = threading.Lock()
_last_refresh_status: Dict[str, Any] = {
    "last_refreshed_at": None,
    "latest_market_date": None,
    "sectors_fetched": [],
    "sectors_failed": [],
    "is_stale_fallback": False,
    "in_progress": False,
}


def get_cached_latest_date() -> str | None:
    """Returns the latest trading date currently in the feature store (YYYY-MM-DD), or None."""
    try:
        if FEATURES_PARQUET_PATH.exists():
            dates = pd.read_parquet(FEATURES_PARQUET_PATH, columns=["Date"])
        elif FEATURES_CSV_PATH.exists():
            dates = pd.read_csv(FEATURES_CSV_PATH, usecols=["Date"])
        else:
            return None
        if dates.empty:
            return None
        return pd.to_datetime(dates["Date"]).max().strftime("%Y-%m-%d")
    except Exception:
        return None


def is_feature_store_stale(max_age_days: int = 3) -> bool:
    """
    Returns True if the feature store is missing, older than `max_age_days` calendar days,
    or behind today's date on a weekday (Mon-Fri) so daily market updates are picked up.
    """
    latest = get_cached_latest_date()
    if not latest:
        return True
    now = datetime.now()
    latest_dt = datetime.strptime(latest, "%Y-%m-%d")
    age = (now - latest_dt).days
    if age > max_age_days:
        return True
    # On trading weekdays (Mon=0..Fri=4), refresh if latest data is from an earlier day
    if now.weekday() < 5 and latest_dt.date() < now.date():
        return True
    return False


def refresh_live_market_data(retrain_models: bool = False) -> Dict[str, Any]:
    """
    Runs the full live refresh pipeline: yfinance fetch -> clean/align -> feature engineering.
    Thread-safe: skips if another refresh is already running.
    """
    if not _refresh_lock.acquire(blocking=False):
        return {**_last_refresh_status, "message": "Refresh already in progress."}

    _last_refresh_status["in_progress"] = True
    try:
        logger.info("Starting live market data refresh from yfinance...")
        raw_df, fetch_meta = fetch_all_sectors(use_cache_on_failure=True)
        clean_df, _ = clean_and_align_sectors(raw_df)
        features_df, feat_meta = build_full_feature_store(clean_df)

        latest_date = pd.to_datetime(features_df["Date"]).max().strftime("%Y-%m-%d")

        if retrain_models:
            from backend.app.backtest.rotation_strategy import run_sector_rotation_backtest
            from backend.app.models.train_classifier import train_classifier_model
            from backend.app.models.train_forecast import train_forecast_model
            logger.info("Retraining models and recomputing backtest on refreshed data...")
            train_forecast_model()
            train_classifier_model()
            run_sector_rotation_backtest()

        _last_refresh_status.update({
            "last_refreshed_at": datetime.now().isoformat(),
            "latest_market_date": latest_date,
            "total_feature_rows": feat_meta["total_feature_rows"],
            "sectors_fetched": fetch_meta["sectors_fetched"],
            "sectors_failed": fetch_meta["sectors_failed"],
            "is_stale_fallback": fetch_meta["is_stale_fallback"],
            "in_progress": False,
        })
        logger.info(f"Live market data refresh completed. Latest market date: {latest_date}")
        return dict(_last_refresh_status)
    except Exception as e:
        logger.error(f"Live market data refresh failed: {str(e)}")
        _last_refresh_status["in_progress"] = False
        _last_refresh_status["last_error"] = str(e)
        raise
    finally:
        _refresh_lock.release()


def get_refresh_status() -> Dict[str, Any]:
    """Returns metadata about the latest market data refresh."""
    return {
        **_last_refresh_status,
        "latest_market_date": _last_refresh_status["latest_market_date"] or get_cached_latest_date(),
    }
