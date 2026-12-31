import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { KeyRound } from 'lucide-react';
import { BrandLogo } from '../components/common/BrandLogo';
import { Button, SectionCard } from '../components/ui';
import { api, getApiErrorMessage } from '../services/api';
import { useToast } from '../context/ToastContext';

export const ForgotPasswordPage: React.FC = () => {
  const toast = useToast();
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [issuedToken, setIssuedToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const requestToken = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api.post('/auth/password-reset/request/', { email });
      if (res.data.local_reset_token) {
        setIssuedToken(res.data.local_reset_token);
        setToken(res.data.local_reset_token);
      }
      toast.push('info', 'Local Reset Token Issued', res.data.detail);
    } catch (err) {
      toast.push('error', 'Request failed', getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post('/auth/password-reset/confirm/', { token, new_password: newPassword });
      toast.push('success', 'Password Reset Complete', 'You may now sign in with your new password.');
      setIssuedToken(null);
    } catch (err) {
      toast.push('error', 'Reset failed', getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-ivory-100 lab-grid-bg flex flex-col items-center justify-center px-4 py-12">
      <Link to="/" className="mb-8">
        <BrandLogo />
      </Link>
      <SectionCard className="w-full max-w-md p-8">
        <div className="flex items-center gap-2 text-copper-500 font-mono text-[10px] uppercase tracking-[0.2em]">
          <KeyRound className="h-3.5 w-3.5" /> Local Offline Workflow
        </div>
        <h1 className="font-display text-2xl font-semibold text-forest-900 mt-1">
          Reset Password
        </h1>
        <p className="text-xs text-sage-600 mt-2 leading-relaxed">
          Because RecycLens AI runs offline with zero external email APIs, reset tokens are issued
          directly through the local backend.
        </p>

        {!issuedToken ? (
          <form onSubmit={requestToken} className="mt-5 space-y-4">
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Account email address"
              className="w-full px-3 py-2.5 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
            />
            <Button type="submit" loading={loading} className="w-full">
              Generate Local Reset Token
            </Button>
          </form>
        ) : (
          <form onSubmit={confirmReset} className="mt-5 space-y-4">
            <div className="p-3 bg-sage-100 border border-sage-200 rounded-sm">
              <p className="font-mono text-[9px] uppercase tracking-wider text-sage-600">
                Issued Local Token
              </p>
              <p className="font-mono text-xs text-forest-900 break-all mt-1">{issuedToken}</p>
            </div>
            <input
              type="password"
              required
              minLength={8}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              placeholder="New password (min 8 chars)"
              className="w-full px-3 py-2.5 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
            />
            <Button type="submit" loading={loading} className="w-full">
              Apply New Password
            </Button>
          </form>
        )}

        <p className="text-xs text-sage-600 mt-5 text-center">
          <Link to="/login" className="text-forest-800 font-semibold hover:underline">
            Back to Sign In
          </Link>
        </p>
      </SectionCard>
    </div>
  );
};
