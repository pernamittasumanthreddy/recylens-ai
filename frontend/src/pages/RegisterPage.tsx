import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { BrandLogo } from '../components/common/BrandLogo';
import { Button, SectionCard } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { getApiErrorMessage } from '../services/api';

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    organization_name: '',
    password: '',
    password_confirm: '',
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await register(form);
      toast.push('success', 'Account Created', 'Welcome to RecycLens AI.');
      navigate('/overview');
    } catch (err) {
      setError(getApiErrorMessage(err, 'Registration failed.'));
    } finally {
      setLoading(false);
    }
  };

  const set = (key: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm((prev) => ({ ...prev, [key]: e.target.value }));

  return (
    <div className="min-h-screen bg-ivory-100 lab-grid-bg flex flex-col items-center justify-center px-4 py-12">
      <Link to="/" className="mb-8">
        <BrandLogo />
      </Link>
      <SectionCard className="w-full max-w-lg p-8">
        <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-copper-500">
          Registration
        </p>
        <h1 className="font-display text-2xl font-semibold text-forest-900 mt-1">
          Create Laboratory Account
        </h1>
        <p className="text-sm text-sage-600 mt-1.5">
          Register to classify materials, save historical valuations, and export PDF reports.
        </p>

        {error && (
          <div className="mt-4 p-3 bg-red-900/10 border border-red-900/25 text-red-900 text-sm rounded-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1">
                Full Name
              </label>
              <input
                required
                value={form.full_name}
                onChange={set('full_name')}
                className="w-full px-3 py-2.5 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
                placeholder="Jordan Taylor"
              />
            </div>
            <div>
              <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1">
                Phone (Optional)
              </label>
              <input
                value={form.phone}
                onChange={set('phone')}
                className="w-full px-3 py-2.5 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
                placeholder="+1-555-0100"
              />
            </div>
          </div>

          <div>
            <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1">
              Email Address
            </label>
            <input
              type="email"
              required
              value={form.email}
              onChange={set('email')}
              className="w-full px-3 py-2.5 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
              placeholder="name@organization.local"
            />
          </div>

          <div>
            <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1">
              Organization (Optional)
            </label>
            <input
              value={form.organization_name}
              onChange={set('organization_name')}
              className="w-full px-3 py-2.5 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
              placeholder="GreenSort Recovery LLC"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1">
                Password
              </label>
              <input
                type="password"
                required
                minLength={8}
                value={form.password}
                onChange={set('password')}
                className="w-full px-3 py-2.5 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
              />
            </div>
            <div>
              <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1">
                Confirm Password
              </label>
              <input
                type="password"
                required
                minLength={8}
                value={form.password_confirm}
                onChange={set('password_confirm')}
                className="w-full px-3 py-2.5 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
              />
            </div>
          </div>

          <Button type="submit" loading={loading} size="lg" className="w-full mt-2">
            Register &amp; Enter Lab <ArrowRight className="h-4 w-4" />
          </Button>
        </form>

        <p className="text-sm text-sage-600 mt-5 text-center">
          Already registered?{' '}
          <Link to="/login" className="text-forest-800 font-semibold hover:underline">
            Sign in
          </Link>
        </p>
      </SectionCard>
    </div>
  );
};
