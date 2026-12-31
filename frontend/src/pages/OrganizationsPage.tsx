import React, { useEffect, useState } from 'react';
import { Building2, Factory, Handshake, Loader2, MapPin } from 'lucide-react';
import {
  Organization,
  RecyclingCenter,
  ScrapDealer,
  organizationsService,
} from '../services/organizationsService';
import { Badge, PageHeader, SectionCard } from '../components/ui';

type Tab = 'orgs' | 'centers' | 'dealers';

export const OrganizationsPage: React.FC = () => {
  const [tab, setTab] = useState<Tab>('orgs');
  const [orgs, setOrgs] = useState<Organization[]>([]);
  const [centers, setCenters] = useState<RecyclingCenter[]>([]);
  const [dealers, setDealers] = useState<ScrapDealer[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      organizationsService.listOrganizations(),
      organizationsService.listCenters(),
      organizationsService.listDealers(),
    ])
      .then(([o, c, d]) => {
        setOrgs(o);
        setCenters(c);
        setDealers(d);
      })
      .finally(() => setLoading(false));
  }, []);

  const tabs: Array<{ id: Tab; label: string; count: number; icon: React.ReactNode }> = [
    { id: 'orgs', label: 'Organizations', count: orgs.length, icon: <Building2 className="h-3.5 w-3.5" /> },
    { id: 'centers', label: 'Recycling Centers', count: centers.length, icon: <Factory className="h-3.5 w-3.5" /> },
    { id: 'dealers', label: 'Scrap Dealers', count: dealers.length, icon: <Handshake className="h-3.5 w-3.5" /> },
  ];

  return (
    <div>
      <PageHeader
        eyebrow="Network Governance"
        title="Organizations & Facilities"
        description="Inspect registered recycling enterprises, local sorting facilities, and verified scrap dealer counterparties."
      />

      <div className="flex flex-wrap gap-2 mb-6">
        {tabs.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`inline-flex items-center gap-2 px-4 py-2 text-xs font-mono uppercase tracking-wider rounded-sm border transition-colors ${
              tab === t.id
                ? 'bg-forest-800 text-ivory-50 border-forest-800'
                : 'bg-ivory-50 text-forest-900 border-paper-300 hover:bg-sage-100'
            }`}
          >
            {t.icon} {t.label} ({t.count})
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <Loader2 className="h-6 w-6 animate-spin text-forest-800" />
        </div>
      ) : tab === 'orgs' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {orgs.map((o) => (
            <SectionCard key={o.id}>
              <div className="flex items-start justify-between gap-2 mb-2">
                <h3 className="font-display text-xl font-semibold text-forest-900">{o.name}</h3>
                <Badge variant={o.is_active ? 'lime' : 'danger'}>
                  {o.is_active ? 'Active' : 'Inactive'}
                </Badge>
              </div>
              <p className="font-mono text-[10px] uppercase text-copper-500 mb-3">
                {o.org_type.replace(/_/g, ' ')} &bull; {o.registration_number || 'Unregistered'}
              </p>
              <div className="text-xs text-sage-700 space-y-1">
                <p className="flex items-center gap-1.5">
                  <MapPin className="h-3.5 w-3.5" /> {o.city || '—'}, {o.country || '—'}
                </p>
                <p>Email: {o.contact_email || '—'}</p>
                <p className="font-mono pt-2 text-forest-900">
                  {o.member_count} members &bull; {o.center_count} centers
                </p>
              </div>
            </SectionCard>
          ))}
        </div>
      ) : tab === 'centers' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {centers.map((c) => (
            <SectionCard key={c.id}>
              <div className="flex items-start justify-between gap-2 mb-2">
                <div>
                  <p className="font-mono text-[10px] text-copper-500">{c.facility_code}</p>
                  <h3 className="font-display text-xl font-semibold text-forest-900">{c.name}</h3>
                </div>
                <Badge variant={c.is_operational ? 'lime' : 'copper'}>
                  {c.is_operational ? 'Operational' : 'Paused'}
                </Badge>
              </div>
              <p className="text-xs text-sage-700 mt-2">
                Capacity: <strong className="font-mono text-forest-900">{c.capacity_tonnes_per_day} t/day</strong> &bull; {c.operating_hours}
              </p>
              <p className="text-xs text-sage-600 mt-1">Manager: {c.manager_name || 'Unassigned'}</p>
              <div className="flex flex-wrap gap-1.5 mt-3">
                {c.accepted_categories.map((cat) => (
                  <Badge key={cat} variant="sage">{cat.replace(/_/g, ' ')}</Badge>
                ))}
              </div>
            </SectionCard>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {dealers.map((d) => (
            <SectionCard key={d.id}>
              <div className="flex items-start justify-between gap-2 mb-2">
                <h3 className="font-display text-xl font-semibold text-forest-900">{d.business_name}</h3>
                <Badge variant={d.is_verified ? 'lime' : 'sage'}>
                  {d.is_verified ? 'Verified' : 'Pending'}
                </Badge>
              </div>
              <p className="text-xs text-sage-700">
                Contact: {d.contact_person} &bull; {d.phone || d.email}
              </p>
              <p className="font-mono text-xs text-forest-900 mt-2">
                Reliability: {d.reliability_rating} / 5.0 &bull; License {d.license_number || 'N/A'}
              </p>
              <div className="flex flex-wrap gap-1.5 mt-3">
                {d.specialized_categories.map((cat) => (
                  <Badge key={cat} variant="ivory">{cat.replace(/_/g, ' ')}</Badge>
                ))}
              </div>
            </SectionCard>
          ))}
        </div>
      )}
    </div>
  );
};
