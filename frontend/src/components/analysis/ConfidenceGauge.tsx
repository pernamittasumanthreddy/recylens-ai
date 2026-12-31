import React from 'react';
import { motion } from 'framer-motion';

interface ConfidenceGaugeProps {
  value: number; // 0..100
  label: string;
  size?: number;
  sublabel?: string;
}

export const ConfidenceGauge: React.FC<ConfidenceGaugeProps> = ({
  value,
  label,
  size = 92,
  sublabel,
}) => {
  const clamped = Math.max(0, Math.min(100, value));
  const stroke = 7;
  const r = (size - stroke * 2) / 2;
  const circumference = 2 * Math.PI * r;
  const offset = circumference * (1 - clamped / 100);
  const color = clamped >= 75 ? '#96C23D' : clamped >= 50 ? '#B8734A' : '#7F1D1D';

  return (
    <div className="inline-flex flex-col items-center">
      <div className="relative" style={{ width: size, height: size }}>
        <svg viewBox={`0 0 ${size} ${size}`} className="w-full h-full -rotate-90">
          <circle
            cx={size / 2}
            cy={size / 2}
            r={r}
            fill="none"
            stroke="#DFD6C0"
            strokeWidth={stroke}
          />
          <motion.circle
            cx={size / 2}
            cy={size / 2}
            r={r}
            fill="none"
            stroke={color}
            strokeWidth={stroke}
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 0.9, ease: 'easeOut' }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="font-mono text-base font-bold text-forest-900">
            {clamped.toFixed(0)}
          </span>
          {sublabel && (
            <span className="font-mono text-[8px] uppercase text-sage-600">{sublabel}</span>
          )}
        </div>
      </div>
      <span className="font-mono text-[10px] uppercase tracking-wider text-sage-700 mt-1.5">
        {label}
      </span>
    </div>
  );
};
