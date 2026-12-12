# AirAware – System Architecture, DFD & UML Diagrams

## 1. System Architecture Diagram

```mermaid
flowchart LR
    User["User (Desktop / Mobile PWA)"] -->|HTTPS / REST + JWT| React["React + Vite PWA\n(Chart.js, Service Worker, Geolocation)"]
    React -->|"/api/*"| Flask["Flask REST API\n(Auth, AQI, ML, Advisory, Admin)"]
    Flask -->|SQLAlchemy / PyMySQL| MySQL[("MySQL 8.0\nairaware_db")]
    Flask -->|HTTPS JSON| OpenMeteo["Open-Meteo APIs\n(Air Quality + Geocoding)"]
    Flask -->|Joblib Inference| ML["ML Engine\n(LR / Random Forest / XGBoost)"]
    ML -->|Artifacts & Metrics| Artifacts[("ml/artifacts/\nbest_model.joblib")]
```

---

## 2. Data Flow Diagram (DFD)

### Level 0 (Context Diagram)
```mermaid
flowchart LR
    U["User / Admin"] -->|Coordinates, Preferences, Credentials| S(("0.0 AirAware\nSystem"))
    S -->|Live AQI, 24h Forecast, Alerts, Advisory| U
    OM["Open-Meteo API"] -->|Hourly Pollutants & Geocoding| S
    S <-->|Read / Write Records| DB[("MySQL Database")]
```

### Level 1 DFD
```mermaid
flowchart TD
    User["User"] -->|Login / Register / Prefs| P1(("1.0 Auth &\nPreferences"))
    P1 <--> DB1[("users, user_preferences")]

    User -->|GPS / City Query| P2(("2.0 Live AQI &\nLocation Service"))
    OM["Open-Meteo API"] -->|Pollutants & Coords| P2
    P2 --> DB2[("aqi_records, saved_locations")]
    P2 -->|AQI + Dominant Pollutant| P3(("3.0 Health Advisory\n& Alert Engine"))
    DB1 -->|Threshold & Sensitivity| P3
    P3 -->|Alert Notification| DB3[("notifications")]
    P3 -->|Personalized Tips| User

    DB2 -->|Last 24h Series| P4(("4.0 ML Forecast\nService"))
    OM -->|Recent 48h Series| P4
    P4 -->|24h Predictions| DB4[("prediction_history")]
    P4 -->|Forecast & Metrics| User
```

---

## 3. UML Diagrams

### 3.1 Use Case Diagram (Structured Flow)
```mermaid
flowchart LR
    Guest["Guest User"] --> UC1["View Live AQI & Pollutants"]
    Guest --> UC2["Search Cities & Compare AQI"]
    Guest --> UC3["View 24h ML Forecast"]
    Guest --> UC4["Use Advisory Simulator"]

    Reg["Registered User"] --> UC1
    Reg --> UC2
    Reg --> UC3
    Reg --> UC5["Save & Manage Locations"]
    Reg --> UC6["Configure Threshold & Sensitivity"]
    Reg --> UC7["Receive Unhealthy-Air Alerts"]

    Admin["Administrator"] --> UC8["View System Telemetry"]
    Admin --> UC9["Manage / Suspend Users"]
    Admin --> UC10["Retrain ML Models"]
```

### 3.2 Class / Entity-Relationship Diagram (Database & ORM)
```mermaid
classDiagram
    class User {
        +int id
        +string full_name
        +string email
        +string password_hash
        +string role
        +bool is_active
    }
    class UserPreference {
        +int id
        +int user_id
        +int aqi_alert_threshold
        +string health_sensitivity
        +bool push_alerts_enabled
        +string default_city
    }
    class SavedLocation {
        +int id
        +int user_id
        +string city_name
        +float latitude
        +float longitude
        +bool is_primary
    }
    class AqiRecord {
        +int id
        +string city_name
        +datetime recorded_at
        +int aqi_value
        +float pm25
        +float pm10
        +float o3
        +float no2
        +float so2
        +float co
    }
    class PredictionHistory {
        +int id
        +string city_name
        +datetime predicted_for
        +int horizon_hours
        +float predicted_aqi
        +string model_name
    }
    class Notification {
        +int id
        +int user_id
        +string city_name
        +int aqi_value
        +string severity
        +bool is_read
    }

    User "1" --> "1" UserPreference : has
    User "1" --> "*" SavedLocation : saves
    User "1" --> "*" Notification : receives
    SavedLocation "1" --> "*" AqiRecord : tracks
```

### 3.3 Sequence Diagram – Real-Time AQI Fetch & Alert Trigger
```mermaid
sequenceDiagram
    actor U as User (React PWA)
    participant API as Flask Backend
    participant OM as Open-Meteo API
    participant DB as MySQL DB

    U->>API: GET /api/aqi/current?lat=...&lon=... (Bearer JWT)
    API->>OM: GET /v1/air-quality?hourly=pm2_5,pm10...
    OM-->>API: JSON current + hourly pollutants
    API->>API: Calculate EPA sub-indices & overall AQI
    API->>DB: Upsert hourly AqiRecord
    API->>DB: Check UserPreference threshold
    alt AQI >= threshold
        API->>DB: Insert deduplicated Notification
    end
    API-->>U: 200 OK (AQI, pollutants, alert_triggered)
```
