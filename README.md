# 📈 MarketPulse AI — AI-Driven NSE Sectoral Analysis & Forecasting

![Frontend](https://img.shields.io/badge/FRONTEND-REACT_%26_VITE-000000?style=for-the-badge&logo=react&logoColor=61DAFB)
![Backend](https://img.shields.io/badge/BACKEND-FASTAPI_%26_PYTHON-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![ML](https://img.shields.io/badge/ML-SCIKIT--LEARN_RANDOM_FOREST-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)
![Data](https://img.shields.io/badge/DATA-YFINANCE_%26_PANDAS-150458?style=for-the-badge&logo=pandas&logoColor=white)

An end-to-end AI-driven NSE sectoral index analysis, forecasting, and health classification dashboard designed for quantitative researchers and retail investors. MarketPulse AI combines live daily market data, pure `pandas`/`numpy` technical feature engineering, machine learning sector health classification, short-term return forecasting, and TreeSHAP explainability in one platform.

* **Live Demo (Frontend on Vercel):** [https://ai-based-sector-performance-analysi.vercel.app/](https://ai-based-sector-performance-analysi.vercel.app/)
* **Live API (Backend on Render):** [https://ai-based-sector-performance-analysis-g1rr.onrender.com](https://ai-based-sector-performance-analysis-g1rr.onrender.com)
* **Interactive API Docs:** [https://ai-based-sector-performance-analysis-g1rr.onrender.com/docs](https://ai-based-sector-performance-analysis-g1rr.onrender.com/docs)
* **GitHub Repository:** [Ashu4495/AI-Based-Sector-Performance-Analysis](https://github.com/Ashu4495/AI-Based-Sector-Performance-Analysis)

> **Note:** Render's free tier spins down after ~15 minutes of inactivity, so the very first request after a break may take ~30–50 seconds while the backend wakes up.

---

## 1. Project Overview

MarketPulse AI analyzes India's **8 major NSE sectors** (`IT`, `BANK`, `AUTO`, `PHARMA`, `FMCG`, `METAL`, `ENERGY`, `REALTY`) relative to the **NIFTY 50** benchmark. It evaluates each sector's health (`Strong Buy` → `Strong Avoid`), forecasts 5-day directional returns, explains every prediction with **TreeSHAP**, and simulates a monthly sector-rotation strategy.

---

## 2. Problem & Solution

* **Problem:** Retail investors struggle to spot sector rotation early, and many AI finance tools act as "black boxes" without explaining *why* a sector is rated bullish or bearish.
* **Solution:** MarketPulse AI fetches live OHLCV data daily from Yahoo Finance, computes 22 transparent technical and relative-strength indicators, pairs a `RandomForestClassifier` with `Ridge Regression`, and breaks down every rating using TreeSHAP — alongside plain-English decision cues directly in the UI.

---

## 3. Key Features

* **Live Daily Market Data:** Automatically refreshes from `yfinance` every trading weekday (Mon–Fri) via a background scheduler, plus an on-demand **Refresh Live Data** button in the dashboard (`POST /refresh`).
* **Sector Health Classification:** Rates each sector into 5 clear buckets (`Strong Buy`, `Buy`, `Neutral`, `Avoid`, `Strong Avoid`) with plain-English action cues.
* **5-Day Return Forecasting:** Predicts short-term returns and direction using Ridge Regression with a confidence band.
* **Model Explainability (SHAP):** Shows the top driving technical indicators behind each sector's rating.
* **Strategy Backtesting:** Compares a monthly top-health sector-rotation strategy against NIFTY 50 buy-and-hold (live metrics loaded directly on the dashboard).
* **Plain-English Guides:** Built-in explanations on the Overview and Leaderboard explaining *why* sectors, relative strength, RSI, MACD, moving averages, and volatility are analyzed.
* **Modern Trading-Desk UI:** Responsive React dashboard with interactive Recharts visualizations, live ticker strip, and Light/Dark theme toggle.

---

## 4. System Architecture

```mermaid
flowchart TD
    YahooFinance[(Yahoo Finance)] --> |Live Daily OHLCV| DataRefresh[Fetch, Clean & Daily Refresh]
    DataRefresh --> Store[(Parquet / CSV Feature Store)]
    Store --> FeatureEngineering[Technical Feature Engineering]
    FeatureEngineering --> MLModels[Random Forest + Ridge + SHAP]
    MLModels --> FastAPI[FastAPI Backend on Render]
    Store --> FastAPI
    FastAPI <--> |REST API| React[React + Vite Frontend on Vercel]
    React --> User((User))
```

---

## 5. Tech Stack

| Category | Technology |
| --- | --- |
| **Frontend** | React, Vite, Tailwind CSS, Recharts, Lucide React |
| **Backend** | Python, FastAPI, Uvicorn, Pydantic |
| **Data & Features** | `yfinance`, Pandas, NumPy, PyArrow |
| **AI / ML & Explainability** | `scikit-learn` (Random Forest, Ridge Regression), SHAP (TreeSHAP), Joblib |
| **Storage** | File-based Parquet & CSV feature store (with automatic CSV fallback in containers) |
| **Deployment** | Vercel (Frontend), Render Docker Web Service (Backend) |
| **Dev Tooling** | `concurrently` (single-command dev startup), Git, `pytest` |

---

## 6. AI / Machine Learning Summary

### Dataset & Features
* **Assets:** 8 NSE sector indices (`IT`, `BANK`, `AUTO`, `PHARMA`, `FMCG`, `METAL`, `ENERGY`, `REALTY`) + `NIFTY 50` benchmark.
* **Features (22):** Rolling returns, RSI (14), MACD (line, signal, histogram), ROC (10, 20), 5D/20D annualized volatility, ATR (14) & ATR ratio, EMA 20 / SMA 50 distances, relative returns & price ratio vs. NIFTY 50, and clipped volume indicators — computed directly in `pandas` and `numpy` (no `pandas-ta` / `numba` dependency).

### Models & Metrics (Latest Live Dataset: 2020-01-31 → 2026-12-18)

| Model | Hyperparameters | In-Sample (Full Data) | Cross-Validation (Out-of-Sample) | Baseline |
| --- | --- | ---: | ---: | ---: |
| **Health Classifier** (`RandomForestClassifier`, 5 classes) | `n_estimators=150`, `max_depth=6`, `min_samples_leaf=10`, `class_weight='balanced'` | `44.04%` accuracy (`42.28%` Macro F1) | `22.22%` accuracy (`20.98%` Macro F1) | `20%` (random) |
| **5-Day Return Forecaster** (`Ridge Regression`) | `alpha=10.0` | `54.79%` directional accuracy | `49.77%` directional accuracy (`2.38%` MAE, `3.17%` RMSE) | `50%` (coin flip) |

> **Transparency Note:** Financial return prediction from technical indicators alone is noisy. Out-of-sample CV scores are close to baseline, and the historical backtest reflects in-sample evaluation over the training window. Use MarketPulse AI for **education and research only — not financial advice**.

---

## 7. API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/healthcheck` | Service health status |
| `GET` | `/sectors` | Leaderboard of all 8 sectors with health labels and 5-day forecasts |
| `GET` | `/sectors/{sector}` | Detailed price history, indicators, forecast, and SHAP drivers |
| `GET` | `/forecast/{sector}` | 5-day return forecast and confidence interval |
| `GET` | `/health/{sector}` | Latest health label and top SHAP feature contributions |
| `GET` | `/backtest` | Strategy vs. NIFTY 50 metrics, trade log, and equity curve |
| `POST` | `/refresh` | Trigger an on-demand live `yfinance` refresh (`?retrain=true` optional) |
| `GET` | `/refresh/status` | Latest market date and refresh status metadata |

---

## 8. Project Structure

```text
AI-Based-Sector-Performance-Analysis/
│
├── backend/
│   ├── app/
│   │   ├── api/             # FastAPI REST endpoints
│   │   ├── backtest/        # Sector rotation strategy simulator
│   │   ├── core/            # Configuration and logging
│   │   ├── data/            # Live fetching, cleaning, daily refresh, and storage
│   │   ├── features/        # Technical indicator engineering (pandas/numpy)
│   │   ├── models/          # ML training, prediction, SHAP logic, and artifacts
│   │   ├── schemas/         # Pydantic response models
│   │   └── main.py          # FastAPI entry point & daily refresh scheduler
│   ├── scripts/             # Standalone utility scripts (verify_tickers.py)
│   └── tests/               # Pytest suite
│
├── frontend/
│   ├── public/              # Static assets (logo.png)
│   ├── src/
│   │   ├── api/             # API client wrapper
│   │   ├── components/      # Reusable React components (Charts, Leaderboard, Navbar)
│   │   ├── context/         # Theme context (Light / Dark)
│   │   ├── pages/           # Views (Landing, Dashboard, SectorDetail, Backtest)
│   │   ├── styles/          # CSS and Tailwind tokens
│   │   ├── App.jsx          # Main application state & live refresh wiring
│   │   ├── index.css        # Global styles
│   │   └── main.jsx         # React entry point
│   ├── package.json         # Frontend dependencies
│   └── vite.config.js       # Vite bundler & dev proxy config
│
├── .dockerignore
├── .gitignore
├── Dockerfile               # Multi-stage Docker build (Node 22 + Python 3.11)
├── Procfile                 # Process command for PaaS deployments
├── package.json             # Root script (`npm run dev` runs both servers)
├── pytest.ini
├── README.md
├── render.yaml              # Render Docker Blueprint config
├── requirements.txt         # Python dependencies
└── runtime.txt              # Python runtime version
```

---

## 9. Local Setup & Running

### Prerequisites
* **Python 3.11+**
* **Node.js 20+** (22+ recommended for Vite 8)
* Internet connection (for live `yfinance` market data)

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/Ashu4495/AI-Based-Sector-Performance-Analysis.git
cd AI-Based-Sector-Performance-Analysis

# Install Python dependencies
pip install -r requirements.txt

# Install Frontend dependencies
npm --prefix frontend install
```

### 2. Run Both Frontend & Backend with a Single Command

```bash
npm run dev
```
*(Uses `concurrently` to start both servers together; press `Ctrl+C` to stop both.)*

* **Frontend:** `http://localhost:5173`
* **Backend API:** `http://127.0.0.1:8000` (docs at `http://127.0.0.1:8000/docs`)

### Optional: Manual Data Pipeline & Retraining

```bash
python -m backend.app.data.clean
python -m backend.app.features.engineer
python -m backend.app.models.train_forecast
python -m backend.app.models.train_classifier
python -m backend.app.backtest.rotation_strategy
```

---

## 10. Deployment

* **Backend (Render — Docker Free Tier):** Configured via [Dockerfile](Dockerfile) and [render.yaml](render.yaml). Automatically installs dependencies, falls back to `features.csv` when `.parquet` is absent, and retrains models inside the container to guarantee `scikit-learn` version compatibility.
* **Frontend (Vercel — Free Tier):** Import the repo with **Root Directory:** `frontend`, **Framework:** `Vite`, and set environment variable (Type: **Config**):
  ```env
  VITE_API_URL=https://ai-based-sector-performance-analysis-g1rr.onrender.com
  ```

---

## 11. Disclaimer

MarketPulse AI is built for **educational and research purposes only** and does not constitute financial or investment advice. Machine learning forecasts and historical backtests cannot guarantee future market performance.

---

*🚀 MarketPulse AI — Turning live market data into explainable sector intelligence.* ✨
