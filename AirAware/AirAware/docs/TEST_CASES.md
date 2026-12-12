# AirAware – Test Cases

## 1. Automated Test Suite (`tests/`)
Run with:
```powershell
python -m unittest discover -s tests -v
```

| Test ID | File | Scenario | Expected Result |
|---|---|---|---|
| TC-01 | `test_auth_and_preferences.py` | Register user with valid data | HTTP 201, JWT returned, default preferences & location created |
| TC-02 | `test_auth_and_preferences.py` | Register duplicate email | HTTP 409 conflict |
| TC-03 | `test_auth_and_preferences.py` | Weak password / bad email | HTTP 400 validation error |
| TC-04 | `test_auth_and_preferences.py` | Access `/api/auth/me` without JWT | HTTP 401 unauthorized |
| TC-05 | `test_auth_and_preferences.py` | Update AQI threshold outside 25–500 | HTTP 400 error |
| TC-06 | `test_aqi_and_locations.py` | US EPA AQI calculation (Good vs Unhealthy) | Correct category, sub-indices & dominant pollutant |
| TC-07 | `test_aqi_and_locations.py` | Live AQI exceeds user threshold (165 >= 150) | `AqiRecord` saved and `Notification` auto-created |
| TC-08 | `test_aqi_and_locations.py` | Open-Meteo API outage after prior fetch | Falls back to DB cache (`is_cached=true`) |
| TC-09 | `test_aqi_and_locations.py` | Saved locations CRUD & primary toggle | Location added, primary updates `default_city`, delete succeeds |
| TC-10 | `test_predictions_and_ml.py` | Query `/api/predictions/metrics` before training | Returns `model_trained: false` with no fabricated metrics |
| TC-11 | `test_predictions_and_ml.py` | Build feature vector (<24h vs 24h history) | 20 features for 24h; `ValueError` for <24h |
| TC-12 | `test_advisory_and_admin.py` | Asthma profile advisory at AQI 175 | High risk advisory with respiratory guidance |
| TC-13 | `test_advisory_and_admin.py` | Regular user accesses `/api/admin/overview` | HTTP 403 forbidden |
| TC-14 | `test_advisory_and_admin.py` | Admin suspends user account | User status updated; suspended user gets HTTP 403 on login |

## 2. Manual End-to-End & PWA Acceptance Cases
- **TC-M1 (Geolocation):** Click **Use GPS** in TopBar -> Browser prompts permission -> Dashboard loads coordinates and AQI.
- **TC-M2 (PWA Install):** Open built app (`npm run build && npm run preview`) in Chrome/Edge -> Install icon / **Install App** button appears -> App launches standalone.
- **TC-M3 (Offline Cache):** Load dashboard once online, switch DevTools Network to **Offline**, reload -> `OfflineBanner` appears and last cached AQI data renders.
