import React, { createContext, useContext, useEffect, useState } from "react";
import { api, getStoredToken, setStoredToken } from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [preferences, setPreferences] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .getMe()
      .then((res) => {
        setUser(res.user);
        setPreferences(res.preferences);
      })
      .catch(() => {
        setStoredToken(null);
      })
      .finally(() => setLoading(false));
  }, []);

  async function login(email, password) {
    const res = await api.login({ email, password });
    setStoredToken(res.token);
    setUser(res.user);
    setPreferences(res.preferences);
    return res;
  }

  async function register(payload) {
    const res = await api.register(payload);
    setStoredToken(res.token);
    setUser(res.user);
    setPreferences(res.preferences);
    return res;
  }

  async function savePreferences(updates) {
    const res = await api.updatePreferences(updates);
    setPreferences(res.preferences);
    return res.preferences;
  }

  function logout() {
    setStoredToken(null);
    setUser(null);
    setPreferences(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        preferences,
        loading,
        isAuthenticated: Boolean(user),
        isAdmin: user?.role === "admin",
        login,
        register,
        logout,
        savePreferences,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
