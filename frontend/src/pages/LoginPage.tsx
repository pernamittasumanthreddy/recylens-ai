import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { ArrowRight, Lock, Mail, ShieldCheck } from 'lucide-react';
import heroLabImg from '../assets/images/hero-lab.jpg';
import { BrandLogo } from '../components/common/BrandLogo';
import { Button } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { getApiErrorMessage } from '../services/api';

const DEMO_ACCOUNTS = [
  { label: 'Super Admin', email: 'admin@recyclens.local' },
  { label: 'Center Manager', email: 'manager@recyclens.local' },
  { label: 'Inspector', email: 'inspector@recyclens.local' },
  { label: 'Scrap Dealer', email: 'dealer@recyclens.local' },
  { label: 'Customer', email: 'customer@recyclens.local' },
];

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState('admin@recyclens.local');
  const [password, setPassword] = useState('RecycLens@2026');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const from = (location.state as { from?: { pathname: string } })?.from?.pathname || '/overview';

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const user = await login(email, password);
      toast.push('success', 'Signed in to RecycLens AI', `Welcome back, ${user.full_name}.`);
      navigate(from, { replace: true });
    } catch (err) {
      setError(getApiErrorMessage(err, 'Invalid email or password.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen grid grid-cols-1 lg:grid-cols-12 bg-ivory-100">
      {/* Left studio image panel */}
      <div className="hidden lg:flex lg:col-span-6 relative bg-forest-950 text-ivory-50 flex-col justify-between p-12 overflow-hidden">
        <img
          src={heroLabImg}
          alt="RecycLens AI Studio"
          className="absolute inset-0 h-full w-full object-cover opacity-55"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-forest-950 via-forest-950/75 to-forest-950/50" />
        <div className="relative z-10">
          <Link to="/">
            <BrandLogo variant="light" />
          </Link>
        </div>
        <div className="relative z-10 max-w-md">
          <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-limepulse-300 mb-3">
            Authenticated Laboratory Access
          </p>
          <h1 className="font-display text-4xl font-semibold leading-tight">
            Precision material recovery starts with verifiable data.
          </h1>
          <p className="text-sm text-sage-200 mt-4 leading-relaxed">
            All classification, quality grading, valuation predictions, and PDF report exports run
            locally on this server with zero external cloud dependencies.
          </p>
          <div className="mt-6 flex items-center gap-2 text-xs font-mono text-sage-200">
            <ShieldCheck className="h-4 w-4 text-limepulse-400" />
            Role-Based Access Control &bull; JWT Sessions &bull; Audit Logging
          </div>
        </div>
      </div>

      {/* Right Login Form */}
      <div className="lg:col-span-6 flex flex-col justify-center px-6 sm:px-14 lg:px-20 py-12">
        <div className="w-full max-w-md mx-auto">
          <div className="lg:hidden mb-8">
            <Link to="/">
              <BrandLogo />
            </Link>
          </div>
          <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-copper-500">
            Sign In
          </p>
          <h2 className="font-display text-3xl font-semibold text-forest-900 mt-1">
            Access Intelligence Console
          </h2>
          <p className="text-sm text-sage-600 mt-2">
            Enter your laboratory credentials or select a seeded local role below.
          </p>

          {error && (
            <div className="mt-5 p-3.5 bg-red-900/10 border border-red-900/25 text-red-900 text-sm rounded-sm">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <div>
              <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1.5">
                Email Address
              </label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-sage-400" />
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="w-full pl-10 pr-3 py-2.5 bg-ivory-50 border border-paper-300 rounded-sm text-sm focus:outline-none focus:ring-2 focus:ring-forest-700"
                  placeholder="operator@recyclens.local"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800">
                  Password
                </label>
                <Link
                  to="/forgot-password"
                  className="text-xs text-copper-500 hover:underline font-medium"
                >
                  Forgot password?
                </Link>
              </div>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-sage-400" />
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full pl-10 pr-3 py-2.5 bg-ivory-50 border border-paper-300 rounded-sm text-sm focus:outline-none focus:ring-2 focus:ring-forest-700"
                  placeholder="••••••••"
                />
              </div>
            </div>

            <Button type="submit" loading={loading} size="lg" className="w-full mt-2">
              Sign In to Lab <ArrowRight className="h-4 w-4" />
            </Button>
          </form>

          {/* Local seeded role selector */}
          <div className="mt-7 pt-6 border-t border-paper-200">
            <p className="font-mono text-[10px] uppercase tracking-[0.18em] text-sage-600 mb-3">
              Quick-Fill Seeded Local Accounts (pw: RecycLens@2026)
            </p>
            <div className="flex flex-wrap gap-2">
              {DEMO_ACCOUNTS.map((acc) => (
                <button
                  key={acc.email}
                  type="button"
                  onClick={() => {
                    setEmail(acc.email);
                    setPassword('RecycLens@2026');
                  }}
                  className="px-2.5 py-1.5 text-xs bg-ivory-200 hover:bg-sage-200 text-forest-900 border border-paper-300 rounded-sm transition-colors"
                >
                  {acc.label}
                </button>
              ))}
            </div>
          </div>

          <p className="text-sm text-sage-600 mt-6">
            New to RecycLens AI?{' '}
            <Link to="/register" className="text-forest-800 font-semibold hover:underline">
              Create an account
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};
