import React, { useEffect, useState } from 'react';
import { ShieldCheck, WifiOff } from 'lucide-react';

export const OfflineStatusBadge: React.FC = () => {
  const [online, setOnline] = useState(
    typeof navigator !== 'undefined' ? navigator.onLine : true
  );

  useEffect(() => {
    const onUp = () => setOnline(true);
    const onDown = () => setOnline(false);
    window.addEventListener('online', onUp);
    window.addEventListener('offline', onDown);
    return () => {
      window.removeEventListener('online', onUp);
      window.removeEventListener('offline', onDown);
    };
  }, []);

  return (
    <span className="inline-flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-wider px-2.5 py-1 rounded-sm border border-sage-200 bg-sage-100 text-forest-800">
      {online ? (
        <>
          <ShieldCheck className="h-3 w-3 text-forest-700" /> Local Mode (0 External APIs)
        </>
      ) : (
        <>
          <WifiOff className="h-3 w-3 text-copper-600" /> Offline &bull; Local Engine Active
        </>
      )}
    </span>
  );
};
