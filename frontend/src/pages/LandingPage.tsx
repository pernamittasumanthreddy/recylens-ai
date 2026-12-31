import React, { useEffect, useState } from 'react';
import { api } from '../services/api';
import { HeroSection } from '../components/landing/HeroSection';
import { RecyclingFlowSection } from '../components/landing/RecyclingFlowSection';
import { MaterialAtlasSection } from '../components/landing/MaterialAtlasSection';
import { FooterSection, LabMetricsSection } from '../components/landing/LabMetricsSection';

interface PublicStats {
  material_categories: number;
  total_assessments: number;
  total_estimated_value: number;
  total_weight_kg: number;
}

export const LandingPage: React.FC = () => {
  const [stats, setStats] = useState<PublicStats | null>(null);

  useEffect(() => {
    api
      .get<PublicStats>('/analytics/public-stats/')
      .then((res) => setStats(res.data))
      .catch(() => {
        // gracefully keep placeholder dashes if backend is offline
      });
  }, []);

  return (
    <main className="min-h-screen bg-ivory-100">
      <HeroSection stats={stats} />
      <RecyclingFlowSection />
      <MaterialAtlasSection />
      <LabMetricsSection />
      <FooterSection />
    </main>
  );
};
