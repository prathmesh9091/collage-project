const PREFIX = "airaware_cache_v1_";

export function saveCachedData(key, data) {
  try {
    localStorage.setItem(
      `${PREFIX}${key}`,
      JSON.stringify({
        savedAt: new Date().toISOString(),
        data,
      })
    );
  } catch {
    // Ignore storage quota errors cleanly
  }
}

export function loadCachedData(key) {
  try {
    const raw = localStorage.getItem(`${PREFIX}${key}`);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch {
    return null;
  }
}
