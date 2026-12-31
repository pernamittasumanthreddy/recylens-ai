import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { api } from '../services/api';
import { RoleCode, User } from '../types';

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<User>;
  register: (payload: {
    email: string;
    full_name: string;
    password: string;
    password_confirm: string;
    organization_name?: string;
    phone?: string;
  }) => Promise<User>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  hasRole: (roles: RoleCode[]) => boolean;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    const token = localStorage.getItem('recyclens_access_token');
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const res = await api.get<User>('/auth/me/');
      setUser(res.data);
    } catch {
      localStorage.removeItem('recyclens_access_token');
      localStorage.removeItem('recyclens_refresh_token');
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const login = async (email: string, password: string): Promise<User> => {
    const res = await api.post('/auth/login/', { email, password });
    localStorage.setItem('recyclens_access_token', res.data.access);
    localStorage.setItem('recyclens_refresh_token', res.data.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const register = async (payload: {
    email: string;
    full_name: string;
    password: string;
    password_confirm: string;
    organization_name?: string;
    phone?: string;
  }): Promise<User> => {
    const res = await api.post('/auth/register/', payload);
    localStorage.setItem('recyclens_access_token', res.data.access);
    localStorage.setItem('recyclens_refresh_token', res.data.refresh);
    setUser(res.data.user);
    return res.data.user;
  };

  const logout = async () => {
    const refresh = localStorage.getItem('recyclens_refresh_token');
    try {
      await api.post('/auth/logout/', { refresh });
    } catch {
      // ignore network error on local logout
    }
    localStorage.removeItem('recyclens_access_token');
    localStorage.removeItem('recyclens_refresh_token');
    setUser(null);
  };

  const hasRole = useCallback(
    (roles: RoleCode[]) => {
      if (!user) return false;
      return roles.includes(user.role_code);
    },
    [user]
  );

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
        refreshUser,
        hasRole,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
