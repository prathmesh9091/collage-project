"""Personalized health recommendation engine based on AQI, sensitivity, and pollutant."""

from utils.aqi_calc import classify_aqi

SENSITIVITY_LABELS = {
    "general": "General Adult",
    "asthma_respiratory": "Asthma / Respiratory Condition",
    "cardiovascular": "Cardiovascular Condition",
    "elderly": "Older Adults (65+)",
    "children": "Children & Infants",
    "outdoor_athlete": "Outdoor Athlete / Runner",
}

SENSITIVITY_TIPS = {
    "general": {
        "moderate": "Normal outdoor activity is safe; keep hydrated if spending many hours outside.",
        "unhealthy_sensitive": "Consider shortening high-intensity outdoor workouts near busy roads.",
        "unhealthy": "Shift cardio workouts indoors and wear an N95/FFP2 mask if commuting outdoors.",
        "very_unhealthy": "Avoid outdoor exertion, keep windows shut, and use indoor air purification.",
    },
    "asthma_respiratory": {
        "moderate": "Carry your rescue inhaler outdoors and monitor for mild wheezing or cough.",
        "unhealthy_sensitive": "Limit outdoor exposure; pre-medicate only as prescribed by your physician.",
        "unhealthy": "Stay indoors with windows sealed; run a HEPA purifier and wear an N95 mask for essential trips.",
        "very_unhealthy": "Strictly avoid outdoor air; keep rescue medication within reach and watch for shortness of breath.",
    },
    "cardiovascular": {
        "moderate": "Opt for light-to-moderate outdoor walks away from heavy traffic corridors.",
        "unhealthy_sensitive": "Avoid strenuous outdoor exertion; fine particles can elevate cardiovascular strain.",
        "unhealthy": "Move exercise indoors and monitor blood pressure/symptoms if feeling fatigued.",
        "very_unhealthy": "Remain indoors in filtered air and contact your doctor if chest discomfort occurs.",
    },
    "elderly": {
        "moderate": "Prefer morning or low-traffic hours for walks.",
        "unhealthy_sensitive": "Reduce prolonged outdoor activities and rest indoors during peak pollution hours.",
        "unhealthy": "Stay indoors with windows closed and keep indoor humidity comfortable.",
        "very_unhealthy": "Avoid going outside; use clean indoor ventilation and monitor respiratory comfort.",
    },
    "children": {
        "moderate": "Outdoor play is fine; watch for unusual coughing in sensitive children.",
        "unhealthy_sensitive": "Shorten outdoor recess and athletic practice; choose indoor games when possible.",
        "unhealthy": "Cancel outdoor sports practices and keep school/home windows closed.",
        "very_unhealthy": "Keep children strictly indoors with filtered air.",
    },
    "outdoor_athlete": {
        "moderate": "Normal training is acceptable; prefer parks over roadside routes.",
        "unhealthy_sensitive": "Lower training intensity and shorten high-ventilation intervals outdoors.",
        "unhealthy": "Move endurance and interval sessions to an indoor gym.",
        "very_unhealthy": "Suspend outdoor training completely and focus on indoor recovery/cross-training.",
    },
}

POLLUTANT_NOTES = {
    "pm25": "Fine particulate matter (PM2.5) penetrates deep into lungs and bloodstream; N95/KN95 respirators and HEPA filters are most effective.",
    "pm10": "Coarse dust (PM10) irritates eyes, nose, and upper airways; keep windows closed during windy conditions.",
    "o3": "Ground-level ozone peaks in sunny afternoon hours; schedule outdoor tasks in the early morning.",
    "no2": "Nitrogen dioxide (NO2) concentrates near traffic corridors; avoid exercising beside busy roadways.",
    "so2": "Sulfur dioxide (SO2) can rapidly trigger bronchospasm in asthmatics; minimize exposure near industrial zones.",
    "co": "Carbon monoxide (CO) reduces oxygen delivery; avoid enclosed garages or heavy traffic jams.",
}


def generate_health_advisory(
    aqi_value: float,
    sensitivity: str = "general",
    dominant_pollutant: str = "pm25",
) -> dict:
    """Build structured personalized health recommendations for the given AQI and profile."""
    aqi = max(0, round(float(aqi_value)))
    meta = classify_aqi(aqi)
    profile = sensitivity if sensitivity in SENSITIVITY_TIPS else "general"
    pollutant_key = dominant_pollutant if dominant_pollutant in POLLUTANT_NOTES else "pm25"

    if aqi <= 50:
        tier = "good"
        risk_level = "Low"
        outdoor_activity = "Ideal conditions for all outdoor activities, exercise, and natural ventilation."
        mask_guidance = "No mask required."
        indoor_guidance = "Open windows to bring in fresh outdoor air."
        personalized_tip = "Great time for outdoor walks, cycling, or ventilating your living space."
    elif aqi <= 100:
        tier = "moderate"
        risk_level = "Moderate"
        outdoor_activity = "Acceptable for most people; sensitive individuals should pace prolonged exertion."
        mask_guidance = "Optional for highly sensitive individuals in heavy traffic."
        indoor_guidance = "Normal ventilation is safe; close roadside windows during rush hour."
        personalized_tip = SENSITIVITY_TIPS[profile]["moderate"]
    elif aqi <= 150:
        tier = "unhealthy_sensitive"
        risk_level = "Elevated"
        outdoor_activity = "Sensitive groups should reduce prolonged or heavy outdoor exertion."
        mask_guidance = "N95/FFP2 mask recommended for sensitive groups outdoors."
        indoor_guidance = "Keep windows closed during peak traffic/haze hours and run indoor filtration."
        personalized_tip = SENSITIVITY_TIPS[profile]["unhealthy_sensitive"]
    elif aqi <= 200:
        tier = "unhealthy"
        risk_level = "High"
        outdoor_activity = "Avoid prolonged outdoor exertion; move workouts indoors."
        mask_guidance = "Wear a well-fitted N95/KN95/FFP2 respirator outdoors."
        indoor_guidance = "Seal windows, use a HEPA air purifier, and avoid burning incense or candles."
        personalized_tip = SENSITIVITY_TIPS[profile]["unhealthy"]
    elif aqi <= 300:
        tier = "very_unhealthy"
        risk_level = "Very High"
        outdoor_activity = "Avoid all outdoor physical activity."
        mask_guidance = "Well-fitted N95/FFP2 mask mandatory for any essential outdoor exposure."
        indoor_guidance = "Operate HEPA purifiers continuously on high and keep all exterior doors/windows sealed."
        personalized_tip = SENSITIVITY_TIPS[profile]["very_unhealthy"]
    else:
        tier = "hazardous"
        risk_level = "Severe"
        outdoor_activity = "Emergency conditions: remain indoors and avoid all outdoor exposure."
        mask_guidance = "N95/P100 respirator required even for brief outdoor transit."
        indoor_guidance = "Create a clean-air room with sealed windows and continuous HEPA filtration."
        personalized_tip = SENSITIVITY_TIPS[profile]["very_unhealthy"]

    return {
        "aqi": aqi,
        "category": meta["category"],
        "color": meta["color"],
        "risk_level": risk_level,
        "tier": tier,
        "sensitivity": profile,
        "sensitivity_label": SENSITIVITY_LABELS[profile],
        "dominant_pollutant": pollutant_key,
        "summary": meta["description"],
        "personalized_tip": personalized_tip,
        "outdoor_activity": outdoor_activity,
        "mask_guidance": mask_guidance,
        "indoor_guidance": indoor_guidance,
        "pollutant_note": POLLUTANT_NOTES[pollutant_key],
    }
