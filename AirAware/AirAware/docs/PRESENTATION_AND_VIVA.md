# AirAware – Presentation Outline & Viva Questions

## 1. Suggested Presentation Slide Deck (10 Slides)
1. **Title Slide:** AirAware – AI-Based Real-Time Air Quality Monitoring, Prediction & Health Advisory System.
2. **Problem Statement & Motivation:** Health impact of PM2.5/O3/NO2 and need for proactive personalized advisories.
3. **Objectives & Scope:** Real-time monitoring, 24h ML prediction, alerts, city comparison, and installable PWA.
4. **System Architecture & Tech Stack:** React + Vite PWA, Flask REST API, MySQL 8, Open-Meteo API, Scikit-learn/XGBoost.
5. **Database Design:** 6 normalized MySQL tables (`users`, `user_preferences`, `saved_locations`, `aqi_records`, `prediction_history`, `notifications`).
6. **Real-Time AQI & US EPA Calculation:** Breakpoint interpolation across 6 pollutants + Browser Geolocation.
7. **ML Pipeline & Anti-Leakage Methodology:** Chronological 80/20 split, lag/rolling features, Linear Regression vs Random Forest vs XGBoost (MAE, RMSE, R²).
8. **Health Advisory & Alert Engine:** Threshold triggers, deduplication, and 6 sensitivity profiles.
9. **PWA & UI Showcase:** Navy/Teal dashboard, Service Worker caching, mobile responsiveness.
10. **Testing, Limitations & Future Scope:** Automated test suite, hyper-local IoT sensor integration, push-server notifications.

---

## 2. Top Viva Questions & Answers

**Q1. Why did you use a chronological train/test split instead of random `train_test_split`?**
> Air quality is a time series with strong autocorrelation. A random split leaks future observations into the training set (e.g., training on 3:00 PM to predict 2:00 PM), which artificially inflates R² and fails in real-world forecasting. Splitting chronologically per city (first 80% past -> train, last 20% future -> test) simulates true future deployment.

**Q2. How did you prevent training-serving skew in your ML pipeline?**
> Both `ml/train_models.py` and `backend/services/ml_service.py` call the exact same `ml/features.py` module (`FEATURE_COLUMNS`). Additionally, pollutant features use 24-hour lags (`pm25_lag_24`, etc.), which are already observed across all 24 forecast horizons, and `SimpleImputer`/`StandardScaler` are encapsulated inside a Scikit-Learn `Pipeline` fit strictly on training data.

**Q3. How is overall AQI calculated from individual pollutants?**
> Using US EPA linear breakpoint interpolation (`backend/utils/aqi_calc.py`), each pollutant (PM2.5, PM10, O3, NO2, SO2, CO) is converted to a 0–500 sub-index after unit conversion (e.g., µg/m³ to ppb/ppm for gases). The overall AQI is the maximum sub-index (or Open-Meteo's `us_aqi` when present), and the pollutant producing the highest sub-index is identified as the dominant pollutant.

**Q4. Why choose Progressive Web App (PWA) instead of separate native iOS/Android apps?**
> A PWA delivers one responsive codebase across desktop and mobile browsers, supports home-screen installation via `manifest.webmanifest`, and caches the app shell plus last known AQI readings via `sw.js` Service Worker for offline resilience.

**Q5. How do unhealthy-air alerts avoid spamming the user on every dashboard refresh?**
> In `backend/services/aqi_service.py`, `evaluate_and_create_alert` checks whether a notification for the same user and city was already created within the past 3 hours before inserting a new record.

**Q6. What happens if Open-Meteo is unreachable or the user loses internet?**
> On the backend, `get_realtime_aqi` catches `OpenMeteoError` and serves the latest persisted row from `aqi_records` marked `is_cached: true`. On the frontend, `sw.js` and `offlineCache.js` serve cached API responses and display an `OfflineBanner`.

**Q7. How is user authentication secured?**
> Passwords are salted and hashed with Werkzeug PBKDF2-SHA256 (`utils/auth.py`). Authenticated sessions use signed HS256 JWT Bearer tokens with expiration (`exp`), and admin routes enforce role-based access control via `@admin_required`.
