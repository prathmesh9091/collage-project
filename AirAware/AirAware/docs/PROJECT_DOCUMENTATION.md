# AirAware – Project Documentation

## 1. Abstract
AirAware is an AI-enabled Real-Time Air Quality Monitoring, 24-Hour Prediction, and Personalized Health Advisory Progressive Web Application (PWA). It integrates live environmental telemetry from the Open-Meteo Air Quality and Geocoding APIs with a Python Flask REST API, MySQL relational persistence, and a leak-free Machine Learning forecasting pipeline comparing Linear Regression, Random Forest, and XGBoost.

## 2. Problem Statement
Urban residents—especially children, older adults, outdoor athletes, and people with asthma or cardiovascular conditions—lack unified tools that combine:
1. Hyper-local real-time pollutant breakdowns (PM2.5, PM10, CO, NO2, SO2, O3),
2. Short-term (24-hour) predictive AQI forecasting,
3. Personalized health recommendations and threshold-based alerts, and
4. Offline-resilient mobile access.

## 3. System Modules
### 3.1 Frontend PWA (`frontend/`)
- **Navy Blue & Teal Dashboard Theme** (`src/styles/theme.css`) with responsive collapsible sidebar and mobile menu.
- **Browser Geolocation & City Search** (`src/context/AqiContext.jsx`, `src/components/TopBar.jsx`).
- **Interactive Visualizations** using Chart.js (`PollutantChart.jsx`, `PredictionChart.jsx`, `ActualVsPredictedChart.jsx`, `CityComparisonChart.jsx`).
- **PWA Offline Resilience** (`public/manifest.webmanifest`, `public/sw.js`, `src/services/offlineCache.js`).

### 3.2 Backend REST API (`backend/`)
- **Authentication & RBAC** (`utils/auth.py`, `routes/auth_routes.py`): PBKDF2 password hashing, HS256 JWT tokens, `user` and `admin` roles.
- **US EPA AQI Engine** (`utils/aqi_calc.py`): Sub-index breakpoints for PM2.5, PM10, O3, NO2, SO2, and CO.
- **Health Advisory Engine** (`utils/health_advisory.py`): Multi-factor guidance combining AQI tier, user sensitivity group (`general`, `asthma_respiratory`, `cardiovascular`, `elderly`, `children`, `outdoor_athlete`), and dominant pollutant.
- **Automatic Alert Service** (`services/aqi_service.py`): Evaluates user thresholds (`user_preferences.aqi_alert_threshold`) and logs deduplicated alerts into `notifications`.
- **Admin Console** (`routes/admin_routes.py`): Telemetry statistics, user suspension/activation, and ML retraining trigger.

### 3.3 Database Design (`database/schema.sql`)
Six normalized InnoDB tables:
1. `users`: Account identity, hashed credentials, role, active flag.
2. `user_preferences`: 1-to-1 alert threshold, sensitivity profile, default city/coordinates.
3. `saved_locations`: 1-to-Many user cities with primary location flag and coordinate uniqueness constraint.
4. `aqi_records`: Hourly historical & live pollutant measurements indexed by `(city_name, recorded_at)`.
5. `prediction_history`: 24-hour forecast logs storing horizon, predicted AQI, model name, and actual AQI slot.
6. `notifications`: Threshold breach alerts with severity (`info`, `warning`, `danger`, `critical`) and read status.

### 3.4 Machine Learning Pipeline (`ml/`)
- **Data Collection** (`collect_data.py`): Fetches 90 days of hourly pollutants + US AQI across 6 cities via Open-Meteo, applies bounded linear interpolation per city without cross-city contamination.
- **Feature Engineering** (`features.py`): Shared strictly past-only features (`aqi_lag_1/2/3/6/12/24`, `aqi_roll_mean_6/24`, `aqi_roll_std_6`, 24-hour lagged pollutants, cyclical hour/day-of-week sin/cos, weekend indicator).
- **Anti-Leakage Split & Training** (`train_models.py`): Per-city chronological 80% train / 20% test split; `StandardScaler` & `SimpleImputer` fit inside Scikit-Learn `Pipeline` exclusively on training data. Evaluates MAE, RMSE, and R² and selects the lowest-RMSE model (`best_model.joblib`).
