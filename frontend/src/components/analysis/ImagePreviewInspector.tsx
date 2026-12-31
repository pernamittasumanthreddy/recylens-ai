import React, { useState } from 'react';
import { ZoomIn, ZoomOut } from 'lucide-react';

interface InspectorProps {
  src: string;
  alt: string;
  filename?: string;
  dimensions?: string;
  checksum?: string;
}

export const ImagePreviewInspector: React.FC<InspectorProps> = ({
  src,
  alt,
  filename,
  dimensions,
  checksum,
}) => {
  const [zoomed, setZoomed] = useState(false);

  return (
    <div className="bg-ivory-50 border border-paper-200 rounded-sm overflow-hidden">
      <div className="relative h-72 bg-forest-950 overflow-hidden">
        <img
          src={src}
          alt={alt}
          onClick={() => setZoomed((z) => !z)}
          className={`w-full h-full object-cover cursor-zoom-in transition-transform duration-300 ${
            zoomed ? 'scale-150 cursor-zoom-out' : 'scale-100'
          }`}
        />
        <button
          type="button"
          onClick={() => setZoomed((z) => !z)}
          aria-label={zoomed ? 'Reset zoom' : 'Zoom image'}
          className="absolute bottom-3 right-3 inline-flex items-center gap-1 bg-forest-950/85 text-ivory-50 px-2.5 py-1.5 rounded-sm text-[10px] font-mono uppercase border border-forest-600"
        >
          {zoomed ? <ZoomOut className="h-3.5 w-3.5" /> : <ZoomIn className="h-3.5 w-3.5" />}
          {zoomed ? '1.0×' : '1.5×'}
        </button>
      </div>
      {(filename || dimensions || checksum) && (
        <div className="px-4 py-2.5 bg-ivory-200/70 border-t border-paper-200 flex flex-wrap justify-between gap-2 text-[10px] font-mono text-sage-700">
          <span className="truncate">{filename || 'specimen'}</span>
          <div className="flex gap-3">
            {dimensions && <span>{dimensions}</span>}
            {checksum && <span title={checksum}>SHA:{checksum.slice(0, 8)}</span>}
          </div>
        </div>
      )}
    </div>
  );
};
