# AirAware – AI-Based Real-Time Air Quality Monitoring, Prediction & Health Advisory System

AirAware is a full-stack Progressive Web App (PWA) built with **React + Vite**, **Python Flask**, **MySQL**, **Open-Meteo Air Quality & Geocoding APIs**, and **Machine Learning (Linear Regression, Random Forest, XGBoost)** for real-time pollutant monitoring, 24-hour AQI forecasting, city comparison, and personalized health protection.

---

## Project Structure

```text
AirAware/
├── .env.example
├── README.md
├── database/
│   ├── schema.sql                  # MySQL 8.0+ tables, FKs, indexes & constraints
│   └── seed.sql                    # Sample reference AQI readings
├── backend/
│   ├── requirements.txt
│   ├── config.py                   # Environment & MySQL SQLAlchemy configuration
│   ├── extensions.py               # SQLAlchemy db instance
│   ├── models.py                   # ORM models (Users, Locations, AqiRecords, etc.)
│   ├── app.py                      # Flask factory, CORS, error handlers & CLI commands
│   ├── routes/                     # REST API Blueprints (auth, aqi, locations, predictions, advisory, notifications, admin)
│   ├── services/                   # Live AQI + alert engine & ML inference service
│   └── utils/                      # HS256 JWT auth, EPA AQI calculator, Open-Meteo client, health advisory rules
├── ml/
│   ├── requirements.txt
│   ├── features.py                 # Shared leak-free lag, rolling & cyclical feature builder
│   ├── collect_data.py             # Historical Open-Meteo data collector & cleaner
│   ├── eda.py                      # Exploratory Data Analysis & matplotlib plots
│   ├── train_models.py             # Chronological train/test split & LR/RF/XGBoost comparison
│   ├── predict.py                  # CLI 24-hour recursive AQI forecast
│   └── AirAware_ML_Pipeline.ipynb  # Complete interactive ML notebook
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   ├── public/
│   │   ├── manifest.webmanifest    # Installable PWA manifest
│   │   ├── sw.js                   # Service Worker (app shell + API offline cache)
│   │   └── icons/                  # Vector PWA icons
│   └── src/
│       ├── styles/theme.css        # Navy Blue & Teal responsive UI theme
│       ├── context/                # AuthContext & AqiContext (GPS, alerts, offline status)
│       ├── services/               # REST API client + localStorage offline fallback
│       ├── components/             # AQI Gauge, Pollutant Cards, Chart.js graphs, Sidebar
│       └── pages/                  # Dashboard, 24h Forecast, Analytics, Compare Cities, Advisory, Admin
├── tests/                          # Automated unit & API integration tests
└── docs/                           # Architecture, DFD, UML diagrams, test cases, documentation & viva guide
```

---

## Quick Start

### 1. Database Setup (MySQL)
```powershell
mysql -u root -p < database/schema.sql
# Optional sample seed data:
mysql -u root -p < database/seed.sql
```
Copy `.env.example` to `.env` and set your `MYSQL_PASSWORD`, `SECRET_KEY`, and `JWT_SECRET_KEY`.

### 2. Backend Setup (Flask)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask --app app init-db
flask --app app seed-admin
python app.py
```
Backend runs at `http://127.0.0.1:5000`.

### 3. Machine Learning Pipeline
```powershell
cd ml
pip install -r requirements.txt
python collect_data.py --past-days 90
python eda.py
python train_models.py
```
This downloads real historical hourly readings from Open-Meteo, runs EDA, trains Linear Regression, Random Forest, and XGBoost on a chronological 80/20 split, and saves `ml/artifacts/best_model.joblib` and `ml/artifacts/model_metrics.json`.

### 4. Frontend PWA Setup (React + Vite)
> Requires Node.js 18+ (`npm`).
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

### 5. Run Automated Tests
```powershell
python -m unittest discover -s tests -v
```

---

## Documentation Index
- [Installation Guide](docs/INSTALLATION_GUIDE.md)
- [Project Documentation](docs/PROJECT_DOCUMENTATION.md)
- [System Architecture, DFD & UML Diagrams](docs/DIAGRAMS.md)
- [Manual & Automated Test Cases](docs/TEST_CASES.md)
- [Presentation Outline & Viva Q&A](docs/PRESENTATION_AND_VIVA.md)
