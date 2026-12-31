import React, { useEffect, useState } from 'react';
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  Activity,
  BarChart3,
  Bell,
  Boxes,
  Building2,
  Cpu,
  Database,
  DollarSign,
  FileBarChart2,
  History,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquareText,
  ScanLine,
  Settings,
  Settings2,
  Shield,
  TrendingUp,
  User as UserIcon,
  Users,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import { BrandLogo } from '../components/common/BrandLogo';
import { cn } from '../utils/formatters';

interface NavItem {
  to: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  adminOnly?: boolean;
}

const PRIMARY_NAV: NavItem[] = [
  { to: '/overview', label: 'Overview', icon: LayoutDashboard },
  { to: '/analyze', label: 'Analyze Material', icon: ScanLine },
  { to: '/history', label: 'Valuation History', icon: History },
  { to: '/inventory', label: 'Material Inventory', icon: Boxes },
  { to: '/insights', label: 'Recovery Insights', icon: TrendingUp },
  { to: '/transactions', label: 'Transactions', icon: DollarSign },
  { to: '/reports', label: 'Reports', icon: FileBarChart2 },
  { to: '/models', label: 'Model Intelligence', icon: Cpu },
];

const SECONDARY_NAV: NavItem[] = [
  { to: '/rates', label: 'Material Rates', icon: BarChart3 },
  { to: '/datasets', label: 'Datasets', icon: Database },
  { to: '/feedback', label: 'Prediction Feedback', icon: MessageSquareText },
  { to: '/organizations', label: 'Organizations', icon: Building2 },
  { to: '/users', label: 'Users & Roles', icon: Users, adminOnly: true },
  { to: '/audit', label: 'Audit Logs', icon: Shield, adminOnly: true },
  { to: '/system-config', label: 'System Config', icon: Settings2, adminOnly: true },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export const AppShellLayout: React.FC = () => {
  const { user, logout, hasRole } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    api
      .get<{ unread_count: number }>('/notifications/unread_count/')
      .then((res) => setUnreadCount(res.data.unread_count))
      .catch(() => {});
  }, []);

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const renderLinks = (items: NavItem[]) =>
    items
      .filter((item) => !item.adminOnly || hasRole(['super_admin', 'recycling_center_manager']))
      .map((item) => {
        const Icon = item.icon;
        return (
          <NavLink
            key={item.to}
            to={item.to}
            onClick={() => setSidebarOpen(false)}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 px-3.5 py-2.5 rounded-sm text-sm transition-all border-l-2',
                isActive
                  ? 'bg-forest-800 text-ivory-50 border-l-limepulse-400 font-medium'
                  : 'text-sage-200 hover:bg-forest-800/50 hover:text-ivory-50 border-l-transparent'
              )
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            <span className="truncate">{item.label}</span>
          </NavLink>
        );
      });

  const sidebarContent = (
    <div className="flex flex-col h-full bg-forest-950 text-ivory-50 border-r border-forest-800">
      <div className="px-5 py-5 border-b border-forest-800/90 flex items-center justify-between">
        <Link to="/">
          <BrandLogo variant="light" />
        </Link>
        <button
          onClick={() => setSidebarOpen(false)}
          className="lg:hidden text-sage-400 hover:text-ivory-50"
          aria-label="Close sidebar"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto px-3 py-5 space-y-6">
        <div>
          <p className="px-3.5 font-mono text-[9px] uppercase tracking-[0.22em] text-sage-400 mb-2">
            Laboratory Workspace
          </p>
          <nav className="space-y-0.5">{renderLinks(PRIMARY_NAV)}</nav>
        </div>
        <div>
          <p className="px-3.5 font-mono text-[9px] uppercase tracking-[0.22em] text-sage-400 mb-2">
            Governance &amp; Data
          </p>
          <nav className="space-y-0.5">{renderLinks(SECONDARY_NAV)}</nav>
        </div>
      </div>

      <div className="p-4 border-t border-forest-800/90 bg-forest-900/50">
        <div className="flex items-center gap-2 mb-3 px-1">
          <Activity className="h-3.5 w-3.5 text-limepulse-400" />
          <span className="font-mono text-[10px] uppercase tracking-widest text-limepulse-300">
            Zero External APIs
          </span>
        </div>
        <div className="flex items-center justify-between gap-2 pt-2 border-t border-forest-800">
          <Link to="/profile" className="flex items-center gap-2.5 min-w-0 group">
            <div className="h-8 w-8 rounded-sm bg-copper-500/20 border border-copper-500/40 flex items-center justify-center text-copper-400 shrink-0">
              <UserIcon className="h-4 w-4" />
            </div>
            <div className="min-w-0">
              <p className="text-xs font-medium text-ivory-50 truncate group-hover:text-limepulse-300">
                {user?.full_name || 'Operator'}
              </p>
              <p className="font-mono text-[9px] uppercase tracking-wider text-sage-400 truncate">
                {user?.role_name || 'Customer'}
              </p>
            </div>
          </Link>
          <button
            onClick={handleLogout}
            title="Sign out"
            className="p-1.5 text-sage-400 hover:text-copper-400 transition-colors"
            aria-label="Sign out"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-ivory-100 flex">
      {/* Desktop rail */}
      <aside className="hidden lg:block w-64 shrink-0 sticky top-0 h-screen">{sidebarContent}</aside>

      {/* Mobile drawer */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-64 h-full shadow-2xl">{sidebarContent}</div>
          <div
            className="flex-1 bg-charcoal-950/60 backdrop-blur-xs"
            onClick={() => setSidebarOpen(false)}
          />
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="sticky top-0 z-30 h-16 bg-ivory-50/90 backdrop-blur-md border-b border-paper-200 px-4 sm:px-8 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 text-forest-900 hover:bg-sage-100 rounded-sm"
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="hidden sm:flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.18em] text-sage-600">
              <span className="h-2 w-2 rounded-full bg-limepulse-500" />
              <span>Local Engine Operational</span>
              {user?.organization_name && (
                <>
                  <span className="text-paper-300">|</span>
                  <span className="text-forest-800">{user.organization_name}</span>
                </>
              )}
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <Link
              to="/notifications"
              className="relative p-2 text-forest-900 hover:bg-sage-100 rounded-sm transition-colors"
              aria-label="Notifications"
            >
              <Bell className="h-4.5 w-4.5" />
              {unreadCount > 0 && (
                <span className="absolute top-1 right-1 h-4 min-w-[16px] px-1 rounded-full bg-copper-500 text-ivory-50 font-mono text-[9px] font-bold flex items-center justify-center">
                  {unreadCount > 9 ? '9+' : unreadCount}
                </span>
              )}
            </Link>
            <Link
              to="/analyze"
              className="inline-flex items-center gap-1.5 bg-forest-800 hover:bg-forest-700 text-ivory-50 px-3.5 py-2 rounded-sm text-xs font-medium transition-colors"
            >
              <ScanLine className="h-3.5 w-3.5 text-limepulse-300" />
              <span className="hidden sm:inline">New Analysis</span>
            </Link>
          </div>
        </header>

        <main className="flex-1 px-4 sm:px-8 py-7 max-w-[1440px] w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
