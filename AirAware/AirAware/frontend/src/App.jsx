import React, { useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import OfflineBanner from "./components/OfflineBanner";
import Sidebar from "./components/Sidebar";
import TopBar from "./components/TopBar";
import { AqiProvider, useAqi } from "./context/AqiContext";
import { AuthProvider } from "./context/AuthContext";
import AdminDashboardPage from "./pages/AdminDashboardPage";
import AnalyticsPage from "./pages/AnalyticsPage";
import CompareCitiesPage from "./pages/CompareCitiesPage";
import DashboardPage from "./pages/DashboardPage";
import HealthAdvisoryPage from "./pages/HealthAdvisoryPage";
import LocationsPage from "./pages/LocationsPage";
import LoginPage from "./pages/LoginPage";
import NotificationsPage from "./pages/NotificationsPage";
import PredictionsPage from "./pages/PredictionsPage";
import PreferencesPage from "./pages/PreferencesPage";
import RegisterPage from "./pages/RegisterPage";

function AppLayout() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const { isOffline, currentAqi } = useAqi();

  return (
    <div className="app-shell">
      <Sidebar mobileOpen={mobileOpen} onClose={() => setMobileOpen(false)} />
      <div className="main-area">
        <TopBar onMenuClick={() => setMobileOpen(true)} />
        <main className="content-container">
          <OfflineBanner
            isOffline={isOffline}
            isCachedSnapshot={Boolean(currentAqi?.is_cached || currentAqi?._offlineCached)}
          />
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/predictions" element={<PredictionsPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/compare" element={<CompareCitiesPage />} />
            <Route path="/advisory" element={<HealthAdvisoryPage />} />
            <Route path="/locations" element={<LocationsPage />} />
            <Route path="/notifications" element={<NotificationsPage />} />
            <Route path="/preferences" element={<PreferencesPage />} />
            <Route path="/admin" element={<AdminDashboardPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AqiProvider>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/*" element={<AppLayout />} />
        </Routes>
      </AqiProvider>
    </AuthProvider>
  );
}
