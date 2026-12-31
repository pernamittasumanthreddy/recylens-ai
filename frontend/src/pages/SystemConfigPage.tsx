import React, { useEffect, useState } from 'react';
import { Loader2, Save, Settings2 } from 'lucide-react';
import { api, getApiErrorMessage } from '../services/api';
import { Badge, Button, PageHeader, SectionCard } from '../components/ui';
import { useToast } from '../context/ToastContext';

interface ConfigEntry {
  key: string;
  category: string;
  description: string;
  value_json: Record<string, unknown>;
  updated_by_name: string | null;
}

export const SystemConfigPage: React.FC = () => {
  const toast = useToast();
  const [entries, setEntries] = useState<ConfigEntry[]>([]);
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [savingKey, setSavingKey] = useState<string | null>(null);

  const load = () => {
    setLoading(true);
    api
      .get<ConfigEntry[]>('/audit/config/')
      .then((res) => {
        setEntries(res.data);
        const map: Record<string, string> = {};
        res.data.forEach((e) => {
          map[e.key] = JSON.stringify(e.value_json, null, 2);
        });
        setDrafts(map);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleSave = async (key: string) => {
    let parsed: Record<string, unknown>;
    try {
      parsed = JSON.parse(drafts[key]);
    } catch {
      toast.push('error', 'Invalid JSON', `Check syntax for configuration key "${key}".`);
      return;
    }
    setSavingKey(key);
    try {
      await api.patch(`/audit/config/${key}/`, { value_json: parsed });
      toast.push('success', 'Configuration Saved', `Updated "${key}".`);
      load();
    } catch (err) {
      toast.push('error', 'Save Failed', getApiErrorMessage(err));
    } finally {
      setSavingKey(null);
    }
  };

  return (
    <div>
      <PageHeader
        eyebrow="Platform Governance"
        title="System Configuration"
        description="Manage local runtime policy documents stored in the database with full audit logging."
      />
      {loading ? (
        <div className="flex justify-center py-16">
          <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
        </div>
      ) : (
        <div className="space-y-4">
          {entries.map((entry) => (
            <SectionCard key={entry.key}>
              <div className="flex flex-wrap items-start justify-between gap-2 mb-3">
                <div>
                  <div className="flex items-center gap-2">
                    <Settings2 className="h-4 w-4 text-forest-700" />
                    <span className="font-mono text-sm font-semibold text-forest-900">
                      {entry.key}
                    </span>
                    <Badge variant="sage">{entry.category}</Badge>
                  </div>
                  <p className="text-xs text-sage-600 mt-1">{entry.description}</p>
                </div>
                <Button
                  size="sm"
                  variant="outline"
                  loading={savingKey === entry.key}
                  icon={<Save className="h-3.5 w-3.5" />}
                  onClick={() => handleSave(entry.key)}
                >
                  Save
                </Button>
              </div>
              <textarea
                rows={4}
                value={drafts[entry.key] || '{}'}
                onChange={(e) => setDrafts((p) => ({ ...p, [entry.key]: e.target.value }))}
                className="w-full font-mono text-xs bg-forest-950 text-limepulse-300 p-3 rounded-sm border border-forest-700"
              />
            </SectionCard>
          ))}
        </div>
      )}
    </div>
  );
};
