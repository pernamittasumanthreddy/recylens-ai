import React from 'react';
import { useAuth } from '../../context/AuthContext';
import { RoleCode } from '../../types';

interface RoleGateProps {
  allow: RoleCode[];
  fallback?: React.ReactNode;
  children: React.ReactNode;
}

export const RoleGate: React.FC<RoleGateProps> = ({ allow, fallback = null, children }) => {
  const { hasRole } = useAuth();
  return hasRole(allow) ? <>{children}</> : <>{fallback}</>;
};
