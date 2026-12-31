import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ToastProvider } from './context/ToastContext';
import { ProtectedRoute } from './components/common/ProtectedRoute';
import { ErrorBoundary } from './components/common/ErrorBoundary';
import { AppShellLayout } from './layouts/AppShellLayout';
import { LandingPage } from './pages/LandingPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { ForgotPasswordPage } from './pages/ForgotPasswordPage';
import { OverviewPage } from './pages/OverviewPage';
import { AnalyzeMaterialPage } from './pages/AnalyzeMaterialPage';
import { AssessmentDetailPage } from './pages/AssessmentDetailPage';
import { ValuationHistoryPage } from './pages/ValuationHistoryPage';
import { InventoryPage } from './pages/InventoryPage';
import { RecoveryInsightsPage } from './pages/RecoveryInsightsPage';
import { TransactionsPage } from './pages/TransactionsPage';
import { MaterialRatesPage } from './pages/MaterialRatesPage';
import { ReportsPage } from './pages/ReportsPage';
import { ModelIntelligencePage } from './pages/ModelIntelligencePage';
import { DatasetsPage } from './pages/DatasetsPage';
import { NotificationsPage } from './pages/NotificationsPage';
import { AuditLogsPage } from './pages/AuditLogsPage';
import { SettingsPage } from './pages/SettingsPage';
import { ProfilePage } from './pages/ProfilePage';
import { OrganizationsPage } from './pages/OrganizationsPage';
import { UsersPage } from './pages/UsersPage';
import { PredictionFeedbackPage } from './pages/PredictionFeedbackPage';
import { SystemConfigPage } from './pages/SystemConfigPage';

export const App: React.FC = () => (
  <ErrorBoundary>
  <AuthProvider>
    <ToastProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />

          <Route
            element={
              <ProtectedRoute>
                <AppShellLayout />
              </ProtectedRoute>
            }
          >
            <Route path="/overview" element={<OverviewPage />} />
            <Route path="/analyze" element={<AnalyzeMaterialPage />} />
            <Route path="/assessments/:id" element={<AssessmentDetailPage />} />
            <Route path="/history" element={<ValuationHistoryPage />} />
            <Route path="/inventory" element={<InventoryPage />} />
            <Route path="/insights" element={<RecoveryInsightsPage />} />
            <Route path="/transactions" element={<TransactionsPage />} />
            <Route path="/rates" element={<MaterialRatesPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/models" element={<ModelIntelligencePage />} />
            <Route path="/datasets" element={<DatasetsPage />} />
            <Route path="/feedback" element={<PredictionFeedbackPage />} />
            <Route path="/organizations" element={<OrganizationsPage />} />
            <Route
              path="/users"
              element={
                <ProtectedRoute allowedRoles={['super_admin', 'recycling_center_manager']}>
                  <UsersPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/system-config"
              element={
                <ProtectedRoute allowedRoles={['super_admin']}>
                  <SystemConfigPage />
                </ProtectedRoute>
              }
            />
            <Route path="/notifications" element={<NotificationsPage />} />
            <Route
              path="/audit"
              element={
                <ProtectedRoute allowedRoles={['super_admin', 'recycling_center_manager']}>
                  <AuditLogsPage />
                </ProtectedRoute>
              }
            />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/profile" element={<ProfilePage />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </ToastProvider>
  </AuthProvider>
  </ErrorBoundary>
);

export default App;
