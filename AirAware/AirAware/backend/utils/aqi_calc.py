"""US EPA Air Quality Index (AQI) breakpoints and classification helpers."""

from typing import Optional

AQI_CATEGORIES = [
    (0, 50, "Good", "#10B981", "Air quality is satisfactory with little or no health risk."),
    (51, 100, "Moderate", "#F59E0B", "Acceptable air quality; unusually sensitive individuals may experience mild effects."),
    (101, 150, "Unhealthy for Sensitive Groups", "#F97316", "Sensitive groups (children, elderly, respiratory patients) may experience health effects."),
    (151, 200, "Unhealthy", "#EF4444", "Everyone may begin to experience health effects; sensitive groups face more serious risk."),
    (201, 300, "Very Unhealthy", "#8B5CF6", "Health alert: risk of health effects is increased for everyone."),
    (301, 500, "Hazardous", "#991B1B", "Health warning of emergency conditions; entire population is likely affected."),
]

# Breakpoints: (C_low, C_high, I_low, I_high)
EPA_BREAKPOINTS = {
    "pm25": [
        (0.0, 9.0, 0, 50),
        (9.1, 35.4, 51, 100),
        (35.5, 55.4, 101, 150),
        (55.5, 125.4, 151, 200),
        (125.5, 225.4, 201, 300),
        (225.5, 325.4, 301, 500),
    ],
    "pm10": [
        (0.0, 54.0, 0, 50),
        (55.0, 154.0, 51, 100),
        (155.0, 254.0, 101, 150),
        (255.0, 354.0, 151, 200),
        (355.0, 424.0, 201, 300),
        (425.0, 604.0, 301, 500),
    ],
    "o3_ppb": [
        (0.0, 54.0, 0, 50),
        (55.0, 70.0, 51, 100),
        (71.0, 85.0, 101, 150),
        (86.0, 105.0, 151, 200),
        (106.0, 200.0, 201, 300),
        (201.0, 604.0, 301, 500),
    ],
    "no2_ppb": [
        (0.0, 53.0, 0, 50),
        (54.0, 100.0, 51, 100),
        (101.0, 360.0, 101, 150),
        (361.0, 649.0, 151, 200),
        (650.0, 1249.0, 201, 300),
        (1250.0, 2049.0, 301, 500),
    ],
    "so2_ppb": [
        (0.0, 35.0, 0, 50),
        (36.0, 75.0, 51, 100),
        (76.0, 185.0, 101, 150),
        (186.0, 304.0, 151, 200),
        (305.0, 604.0, 201, 300),
        (605.0, 1004.0, 301, 500),
    ],
    "co_ppm": [
        (0.0, 4.4, 0, 50),
        (4.5, 9.4, 51, 100),
        (9.5, 12.4, 101, 150),
        (12.5, 15.4, 151, 200),
        (15.5, 30.4, 201, 300),
        (30.5, 50.4, 301, 500),
    ],
}


def _linear_aqi(concentration: float, breakpoints: list[tuple[float, float, int, int]]) -> int:
    c = max(0.0, float(concentration))
    for c_low, c_high, i_low, i_high in breakpoints:
        if c <= c_high:
            if c < c_low:
                c = c_low
            return round(((i_high - i_low) / (c_high - c_low)) * (c - c_low) + i_low)
    return 500


def calculate_pollutant_sub_indices(pollutants: dict[str, Optional[float]]) -> dict[str, Optional[int]]:
    """Compute US EPA sub-indices from concentrations given in ug/m3."""
    sub_indices: dict[str, Optional[int]] = {}

    pm25 = pollutants.get("pm25")
    sub_indices["pm25"] = _linear_aqi(round(pm25, 1), EPA_BREAKPOINTS["pm25"]) if pm25 is not None else None

    pm10 = pollutants.get("pm10")
    sub_indices["pm10"] = _linear_aqi(round(pm10), EPA_BREAKPOINTS["pm10"]) if pm10 is not None else None

    o3 = pollutants.get("o3")
    sub_indices["o3"] = _linear_aqi(round(o3 / 1.96), EPA_BREAKPOINTS["o3_ppb"]) if o3 is not None else None

    no2 = pollutants.get("no2")
    sub_indices["no2"] = _linear_aqi(round(no2 / 1.88), EPA_BREAKPOINTS["no2_ppb"]) if no2 is not None else None

    so2 = pollutants.get("so2")
    sub_indices["so2"] = _linear_aqi(round(so2 / 2.62), EPA_BREAKPOINTS["so2_ppb"]) if so2 is not None else None

    co = pollutants.get("co")
    sub_indices["co"] = _linear_aqi(round(co / 1145.0, 1), EPA_BREAKPOINTS["co_ppm"]) if co is not None else None

    return sub_indices


def classify_aqi(aqi_value: float) -> dict[str, str]:
    aqi_int = max(0, round(float(aqi_value)))
    for low, high, category, color, description in AQI_CATEGORIES:
        if low <= aqi_int <= high:
            return {
                "category": category,
                "color": color,
                "description": description,
            }
    return {
        "category": "Hazardous",
        "color": "#991B1B",
        "description": AQI_CATEGORIES[-1][4],
    }


def calculate_overall_aqi(
    pollutants: dict[str, Optional[float]],
    reported_us_aqi: Optional[float] = None,
) -> dict:
    """Return overall AQI, dominant pollutant, sub-indices, and category metadata."""
    sub_indices = calculate_pollutant_sub_indices(pollutants)
    valid = {k: v for k, v in sub_indices.items() if v is not None}

    if reported_us_aqi is not None:
        overall_aqi = max(0, round(float(reported_us_aqi)))
    elif valid:
        overall_aqi = max(valid.values())
    else:
        overall_aqi = 0

    dominant_pollutant = max(valid, key=valid.get) if valid else "pm25"
    meta = classify_aqi(overall_aqi)

    return {
        "aqi": overall_aqi,
        "dominant_pollutant": dominant_pollutant,
        "sub_indices": sub_indices,
        "category": meta["category"],
        "color": meta["color"],
        "description": meta["description"],
    }
