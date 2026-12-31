import React, { useEffect, useState } from 'react';
import { Database, Loader2, RefreshCw } from 'lucide-react';
import { api, getApiErrorMessage } from '../services/api';
import { Badge, Button, PageHeader, SectionCard } from '../components/ui';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';

interface DatasetRecord {
  id: string;
  name: string;
  description: string;
  storage_path: string;
  total_items: number;
  duplicate_count: number;
  class_distribution: Record<string, number>;
  status: string;
  is_development_data: boolean;
}

export const DatasetsPage: React.FC = () => {
  const { hasRole } = useAuth();
  const toast = useToast();
  const [datasets, setDatasets] = useState<DatasetRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [scanning, setScanning] = useState(false);

  const load = () => {
    setLoading(true);
    api
      .get<{ results: DatasetRecord[] }>('/ml/datasets/')
      .then((res) => setDatasets(res.data.results))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, []);

  const handleScan = async () => {
    setScanning(true);
    try {
      await api.post('/ml/datasets/scan_local/', {});
      toast.push('success', 'Dataset Scanned', 'Class counts and SHA-256 duplicate audit refreshed.');
      load();
    } catch (err) {
      toast.push('error', 'Scan failed', getApiErrorMessage(err));
    } finally {
      setScanning(false);
    }
  };

  return (
    <div>
      <PageHeader
        eyebrow="Local Training Corpora"
        title="Dataset Management"
        description="Inspect locally stored image folders, verify class balance, and run SHA-256 duplicate detection before retraining."
        actions={
          hasRole(['super_admin']) && (
            <Button
              size="sm"
              loading={scanning}
              icon={<RefreshCw className="h-3.5 w-3.5" />}
              onClick={handleScan}
            >
              Scan Local Dataset
            </Button>
          )
        }
      />

      {loading ? (
        <div className="flex justify-center py-16">
          <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
        </div>
      ) : (
        <div className="space-y-5">
          {datasets.map((ds) => (
            <SectionCard key={ds.id}>
              <div className="flex flex-wrap items-start justify-between gap-4 mb-4">
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <Database className="h-4 w-4 text-forest-700" />
                    <h2 className="font-display text-xl font-semibold text-forest-900">{ds.name}</h2>
                    <Badge variant={ds.is_development_data ? 'copper' : 'lime'}>
                      {ds.is_development_data ? 'Development Sample' : ds.status}
                    </Badge>
                  </div>
                  <p className="text-xs text-sage-600 font-mono">{ds.storage_path}</p>
                </div>
                <div className="flex gap-4 text-xs font-mono">
                  <span>
                    Total: <strong className="text-forest-900">{ds.total_items}</strong>
                  </span>
                  <span>
                    Duplicates: <strong className="text-copper-600">{ds.duplicate_count}</strong>
                  </span>
                </div>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5">
                {Object.entries(ds.class_distribution).map(([cls, count]) => (
                  <div key={cls} className="p-3 bg-ivory-200 border border-paper-300 rounded-sm">
                    <p className="text-[10px] font-mono uppercase text-sage-700 truncate">{cls}</p>
                    <p className="font-display text-xl font-semibold text-forest-900 mt-1">{count}</p>
                  </div>
                ))}
              </div>
            </SectionCard>
          ))}
        </div>
      )}
    </div>
  );
};
