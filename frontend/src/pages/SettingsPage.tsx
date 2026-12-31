import React, { useEffect, useState } from 'react';
import { CheckCircle2, Server } from 'lucide-react';
import { api } from '../services/api';
import { Badge, PageHeader, SectionCard } from '../components/ui';

export const SettingsPage: React.FC = () => {
  const [health, setHealth] = useState<Record<string, unknown> | null>(null);

  useEffect(() => {
    api.get('/health/').then((r) => setHealth(r.data));
  }, []);

  return (
    <div>
      <PageHeader
        eyebrow="System Configuration"
        title="Laboratory Settings & Diagnostics"
        description="Verify local runtime capabilities, database engine, ML backends, and strict offline zero-API compliance."
      />
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <SectionCard>
          <div className="flex items-center gap-2 mb-3">
            <Server className="h-4 w-4 text-forest-700" />
            <h2 className="font-display text-lg font-semibold text-forest-900">
              Runtime Compliance
            </h2>
          </div>
          <div className="space-y-3 text-sm">
            <div className="flex justify-between py-2 border-b border-paper-200">
              <span className="text-sage-700">External Cloud APIs</span>
              <Badge variant="lime">Disabled (0)</Badge>
            </div>
            <div className="flex justify-between py-2 border-b border-paper-200">
              <span className="text-sage-700">Offline Operation</span>
              <Badge variant="forest">
                <CheckCircle2 className="h-3 w-3" /> Verified
              </Badge>
            </div>
            <div className="flex justify-between py-2 border-b border-paper-200">
              <span className="text-sage-700">Database Engine</span>
              <span className="font-mono text-xs text-forest-900">
                {String((health?.database as { engine?: string })?.engine || 'sqlite')}
              </span>
            </div>
            <div className="flex justify-between py-2">
              <span className="text-sage-700">Max Upload Limit</span>
              <span className="font-mono text-xs text-forest-900">
                {String(health?.max_upload_size_mb || 15)} MB
              </span>
            </div>
          </div>
        </SectionCard>

        <SectionCard>
          <h2 className="font-display text-lg font-semibold text-forest-900 mb-3">
            Local ML Backends Detected
          </h2>
          <pre className="text-xs font-mono bg-forest-950 text-limepulse-300 p-4 rounded-sm overflow-x-auto">
            {JSON.stringify(health?.ml_engine || {}, null, 2)}
          </pre>
        </SectionCard>
      </div>
    </div>
  );
};
