-- ============================================================================
-- AirAware Database Schema (MySQL 8.0+)
-- AI-Based Real-Time Air Quality Monitoring, Prediction & Health Advisory System
-- ============================================================================

CREATE DATABASE IF NOT EXISTS airaware_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE airaware_db;

-- ----------------------------------------------------------------------------
-- 1. Users Table
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(180) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') NOT NULL DEFAULT 'user',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_users_email (email),
    INDEX idx_users_role (role)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 2. User Preferences Table (1-to-1 with Users)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS user_preferences (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    aqi_alert_threshold INT NOT NULL DEFAULT 150,
    health_sensitivity ENUM(
        'general',
        'asthma_respiratory',
        'cardiovascular',
        'elderly',
        'children',
        'outdoor_athlete'
    ) NOT NULL DEFAULT 'general',
    preferred_unit ENUM('metric', 'imperial') NOT NULL DEFAULT 'metric',
    email_alerts_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    push_alerts_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    default_city VARCHAR(120) NOT NULL DEFAULT 'New Delhi',
    default_latitude DECIMAL(9, 6) NOT NULL DEFAULT 28.613900,
    default_longitude DECIMAL(9, 6) NOT NULL DEFAULT 77.209000,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_preferences_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_alert_threshold CHECK (aqi_alert_threshold BETWEEN 25 AND 500)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 3. Saved Locations Table (1-to-Many with Users)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS saved_locations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    city_name VARCHAR(120) NOT NULL,
    country VARCHAR(100) NULL,
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_locations_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT uq_user_city_coords UNIQUE (user_id, latitude, longitude),
    INDEX idx_locations_user (user_id),
    INDEX idx_locations_city (city_name)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 4. AQI Records Table (Historical & Real-Time Measurements)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS aqi_records (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    location_id INT NULL,
    city_name VARCHAR(120) NOT NULL,
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    recorded_at DATETIME NOT NULL,
    aqi_value INT NOT NULL,
    aqi_category VARCHAR(64) NOT NULL,
    pm25 DECIMAL(8, 2) NULL,
    pm10 DECIMAL(8, 2) NULL,
    co DECIMAL(10, 2) NULL,
    no2 DECIMAL(8, 2) NULL,
    so2 DECIMAL(8, 2) NULL,
    o3 DECIMAL(8, 2) NULL,
    source VARCHAR(50) NOT NULL DEFAULT 'open-meteo',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_aqi_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT fk_aqi_location
        FOREIGN KEY (location_id) REFERENCES saved_locations(id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX idx_aqi_city_time (city_name, recorded_at),
    INDEX idx_aqi_coords_time (latitude, longitude, recorded_at),
    INDEX idx_aqi_recorded_at (recorded_at)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 5. Prediction History Table (24-Hour ML Forecast Logs)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS prediction_history (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    city_name VARCHAR(120) NOT NULL,
    latitude DECIMAL(9, 6) NOT NULL,
    longitude DECIMAL(9, 6) NOT NULL,
    predicted_for DATETIME NOT NULL,
    horizon_hours TINYINT NOT NULL,
    predicted_aqi DECIMAL(7, 2) NOT NULL,
    predicted_category VARCHAR(64) NOT NULL,
    actual_aqi INT NULL,
    model_name VARCHAR(80) NOT NULL,
    model_version VARCHAR(40) NOT NULL DEFAULT '1.0.0',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_prediction_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT chk_horizon_hours CHECK (horizon_hours BETWEEN 1 AND 72),
    INDEX idx_pred_city_for (city_name, predicted_for),
    INDEX idx_pred_created (created_at)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 6. Notifications Table (Unhealthy-Air Alerts & System Advisories)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS notifications (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    city_name VARCHAR(120) NOT NULL,
    aqi_value INT NOT NULL,
    threshold_value INT NOT NULL,
    severity ENUM('info', 'warning', 'danger', 'critical') NOT NULL DEFAULT 'warning',
    title VARCHAR(180) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_notifications_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    INDEX idx_notif_user_read (user_id, is_read, created_at)
) ENGINE=InnoDB;
