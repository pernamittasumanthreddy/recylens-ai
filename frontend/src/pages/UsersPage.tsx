import React, { useEffect, useState } from 'react';
import { Loader2, Search, ShieldCheck, UserCheck, UserX } from 'lucide-react';
import { RoleRecord, usersService } from '../services/usersService';
import { User } from '../types';
import { Badge, Button, PageHeader, SectionCard } from '../components/ui';
import { useToast } from '../context/ToastContext';
import { getApiErrorMessage } from '../services/api';
import { formatDate } from '../utils/formatters';

export const UsersPage: React.FC = () => {
  const toast = useToast();
  const [users, setUsers] = useState<User[]>([]);
  const [roles, setRoles] = useState<RoleRecord[]>([]);
  const [search, setSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState<string | null>(null);

  const load = () => {
    setLoading(true);
    usersService
      .listUsers({
        ...(search ? { search } : {}),
        ...(roleFilter ? { role__code: roleFilter } : {}),
      })
      .then(setUsers)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    usersService.listRoles().then(setRoles);
  }, []);

  useEffect(() => {
    load();
  }, [search, roleFilter]);

  const handleToggle = async (u: User) => {
    setBusyId(u.id);
    try {
      await usersService.toggleActive(u.id);
      toast.push('success', 'Account Updated', `${u.email} status toggled.`);
      load();
    } catch (err) {
      toast.push('error', 'Action Failed', getApiErrorMessage(err));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <div>
      <PageHeader
        eyebrow="Access Control Governance"
        title="Users & RBAC Roles"
        description="Review active operators, inspect role assignments, and activate or suspend accounts with full audit logging."
      />

      <SectionCard className="mb-5">
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-sage-400" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by name, email, or department..."
              className="w-full pl-9 pr-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
            />
          </div>
          <select
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value)}
            className="px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm"
          >
            <option value="">All Roles</option>
            {roles.map((r) => (
              <option key={r.code} value={r.code}>{r.name}</option>
            ))}
          </select>
        </div>
      </SectionCard>

      <SectionCard padded={false} className="overflow-x-auto">
        {loading ? (
          <div className="flex justify-center py-16">
            <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
          </div>
        ) : (
          <table className="w-full text-left text-sm border-collapse min-w-[780px]">
            <thead>
              <tr className="bg-ivory-200 border-b border-paper-300 font-mono text-[10px] uppercase text-sage-700">
                <th className="py-3 px-4">Operator</th>
                <th className="py-3 px-4">Role</th>
                <th className="py-3 px-4">Organization</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Joined</th>
                <th className="py-3 px-4 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-paper-200">
              {users.map((u) => (
                <tr key={u.id} className="hover:bg-ivory-200/40">
                  <td className="py-3 px-4">
                    <p className="font-medium text-forest-900">{u.full_name}</p>
                    <p className="font-mono text-xs text-sage-600">{u.email}</p>
                  </td>
                  <td className="py-3 px-4">
                    <Badge variant="forest">
                      <ShieldCheck className="h-3 w-3" /> {u.role_name}
                    </Badge>
                  </td>
                  <td className="py-3 px-4 text-xs text-sage-700">{u.organization_name || '—'}</td>
                  <td className="py-3 px-4">
                    <Badge variant={u.is_active ? 'lime' : 'danger'}>
                      {u.is_active ? 'Active' : 'Suspended'}
                    </Badge>
                  </td>
                  <td className="py-3 px-4 text-xs text-sage-600">{formatDate(u.date_joined)}</td>
                  <td className="py-3 px-4 text-right">
                    <Button
                      size="sm"
                      variant="outline"
                      loading={busyId === u.id}
                      icon={u.is_active ? <UserX className="h-3.5 w-3.5" /> : <UserCheck className="h-3.5 w-3.5" />}
                      onClick={() => handleToggle(u)}
                    >
                      {u.is_active ? 'Suspend' : 'Activate'}
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </SectionCard>
    </div>
  );
};
