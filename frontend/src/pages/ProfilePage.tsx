import React, { useState } from 'react';
import { Save } from 'lucide-react';
import { api, getApiErrorMessage } from '../services/api';
import { Badge, Button, PageHeader, SectionCard } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';

export const ProfilePage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const toast = useToast();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [jobTitle, setJobTitle] = useState(user?.job_title || '');
  const [saving, setSaving] = useState(false);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await api.patch('/auth/me/', { full_name: fullName, phone, job_title: jobTitle });
      await refreshUser();
      toast.push('success', 'Profile Saved', 'Your laboratory profile has been updated.');
    } catch (err) {
      toast.push('error', 'Save failed', getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <PageHeader
        eyebrow="Account Settings"
        title="Operator Profile"
        description="Manage your contact metadata and inspect your assigned role-based permissions."
      />
      <SectionCard className="max-w-xl">
        <div className="flex items-center justify-between mb-5 pb-4 border-b border-paper-200">
          <div>
            <p className="font-display text-xl font-semibold text-forest-900">{user?.full_name}</p>
            <p className="font-mono text-xs text-sage-600">{user?.email}</p>
          </div>
          <Badge variant="forest">{user?.role_name}</Badge>
        </div>

        <form onSubmit={handleSave} className="space-y-4">
          <div>
            <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1">
              Full Name
            </label>
            <input
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
            />
          </div>
          <div>
            <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1">
              Job Title
            </label>
            <input
              value={jobTitle}
              onChange={(e) => setJobTitle(e.target.value)}
              className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
            />
          </div>
          <div>
            <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800 mb-1">
              Phone
            </label>
            <input
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              className="w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
            />
          </div>
          <Button type="submit" loading={saving} icon={<Save className="h-4 w-4" />}>
            Save Profile
          </Button>
        </form>
      </SectionCard>
    </div>
  );
};
