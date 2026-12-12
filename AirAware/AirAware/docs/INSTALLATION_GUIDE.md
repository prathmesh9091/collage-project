# AirAware – Installation & Execution Guide

## Prerequisites
- **Python 3.10+** (tested on Python 3.13)
- **MySQL Server 8.0+**
- **Node.js 18 LTS or 20 LTS** + **npm** (for building/running the React + Vite PWA frontend)
- Internet access for live Open-Meteo Air Quality & Geocoding API calls and downloading historical ML training data.

---

## Step 1: Configure Environment Variables
From the `AirAware/` root directory:
```powershell
Copy-Item .env.example .env
```
Edit `.env` and update:
- `MYSQL_USER` (default `root`)
- `MYSQL_PASSWORD` (your MySQL root/app password)
- `MYSQL_DATABASE` (`airaware_db`)
- `SECRET_KEY` and `JWT_SECRET_KEY` (random high-entropy strings)

---

## Step 2: Initialize MySQL Database
Start the MySQL Windows service (`MySQL80`) and import `database/schema.sql`:
```powershell
mysql -u root -p -e "SOURCE database/schema.sql;"
```
Optionally load sample reference records:
```powershell
mysql -u root -p -e "SOURCE database/seed.sql;"
```

---

## Step 3: Install & Run the Flask Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask --app app init-db
flask --app app seed-admin
python app.py
```
- `flask --app app seed-admin` creates an administrator account (`admin@airaware.local` / `Admin@1234` unless overridden by `AIRAWARE_ADMIN_EMAIL` / `AIRAWARE_ADMIN_PASSWORD`).
- Health check endpoint: `GET http://127.0.0.1:5000/api/health`

---

## Step 4: Collect Historical Data & Train ML Models
In a new terminal (with the Python environment active):
```powershell
cd ml
pip install -r requirements.txt
python collect_data.py --past-days 90
python eda.py
python train_models.py
```
Outputs generated under `ml/`:
- `ml/data/air_quality_history.csv`
- `ml/artifacts/eda_summary.json` & `ml/artifacts/plots/*.png`
- `ml/artifacts/best_model.joblib`
- `ml/artifacts/model_metrics.json`

---

## Step 5: Install & Run the React PWA Frontend
```powershell
cd frontend
npm install
npm run dev
```
- Development URL: `http://localhost:5173` (proxies `/api/*` to `http://127.0.0.1:5000`).
- Production build:
  ```powershell
  npm run build
  npm run preview
  ```
- To test PWA installation & Service Worker offline caching, run `npm run build` and `npm run preview` (or serve `dist/` over HTTPS/localhost), click **Install App** in Chrome/Edge, and toggle **Offline** in DevTools → Network.
