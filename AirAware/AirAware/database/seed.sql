-- ============================================================================
-- AirAware Seed Data (Optional Initial Sample Locations & Preferences)
-- Note: Demo/admin user accounts should be created via the Flask CLI or
-- /api/auth/register so passwords are always hashed with Werkzeug PBKDF2.
-- ============================================================================

USE airaware_db;

-- Reference AQI records for quick dashboard testing if offline before first live fetch
INSERT INTO aqi_records (
    user_id, location_id, city_name, latitude, longitude, recorded_at,
    aqi_value, aqi_category, pm25, pm10, co, no2, so2, o3, source
) VALUES
    (NULL, NULL, 'New Delhi', 28.613900, 77.209000, NOW() - INTERVAL 3 HOUR, 168, 'Unhealthy', 88.40, 142.10, 920.00, 48.20, 16.50, 62.00, 'seed'),
    (NULL, NULL, 'New Delhi', 28.613900, 77.209000, NOW() - INTERVAL 2 HOUR, 174, 'Unhealthy', 94.10, 151.00, 980.00, 51.30, 17.20, 58.40, 'seed'),
    (NULL, NULL, 'New Delhi', 28.613900, 77.209000, NOW() - INTERVAL 1 HOUR, 162, 'Unhealthy', 76.80, 134.50, 890.00, 44.10, 15.80, 64.90, 'seed'),
    (NULL, NULL, 'Mumbai', 19.076000, 72.877700, NOW() - INTERVAL 1 HOUR, 92, 'Moderate', 31.60, 68.40, 510.00, 29.40, 11.20, 54.00, 'seed'),
    (NULL, NULL, 'Bengaluru', 12.971600, 77.594600, NOW() - INTERVAL 1 HOUR, 58, 'Moderate', 15.40, 38.20, 320.00, 18.60, 6.40, 46.20, 'seed'),
    (NULL, NULL, 'London', 51.507400, -0.127800, NOW() - INTERVAL 1 HOUR, 36, 'Good', 8.50, 18.00, 210.00, 19.80, 3.10, 48.50, 'seed');
