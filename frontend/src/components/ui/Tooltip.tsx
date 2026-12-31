import React from 'react';

export const Tooltip: React.FC<{ text: string; children: React.ReactNode }> = ({
  text,
  children,
}) => (
  <span className="relative group inline-flex items-center">
    {children}
    <span
      role="tooltip"
      className="pointer-events-none opacity-0 group-hover:opacity-100 group-focus-within:opacity-100 transition-opacity absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-2.5 py-1.5 rounded-sm bg-forest-950 text-ivory-50 text-[10px] font-sans leading-snug w-48 text-center shadow-lab z-50"
    >
      {text}
    </span>
  </span>
);
