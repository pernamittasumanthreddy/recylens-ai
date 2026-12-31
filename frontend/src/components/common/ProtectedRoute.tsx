import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { Loader2 } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { RoleCode } from '../../types';

export const ProtectedRoute: React.FC<{
  children: React.ReactNode;
  allowedRoles?: RoleCode[];
}> = ({ children, allowedRoles }) => {
  const { isAuthenticated, loading, user } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="min-h-screen bg-ivory-100 flex flex-col items-center justify-center gap-3">
        <Loader2 className="h-7 w-7 animate-spin text-forest-800" />
        <p className="font-mono text-xs uppercase tracking-widest text-sage-600">
          Initializing Laboratory...
        </p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (allowedRoles && user && !allowedRoles.includes(user.role_code)) {
    return <Navigate to="/overview" replace />;
  }

  return <>{children}</>;
};
