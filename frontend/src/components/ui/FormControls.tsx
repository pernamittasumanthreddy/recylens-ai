import React from 'react';
import { cn } from '../../utils/formatters';

interface FieldProps {
  label: string;
  error?: string;
  hint?: string;
  children: React.ReactNode;
}

export const FormField: React.FC<FieldProps> = ({ label, error, hint, children }) => (
  <div className="space-y-1">
    <label className="block font-mono text-[10px] uppercase tracking-wider text-forest-800">
      {label}
    </label>
    {children}
    {error ? (
      <p className="text-[11px] text-red-900 font-medium">{error}</p>
    ) : hint ? (
      <p className="text-[11px] text-sage-600">{hint}</p>
    ) : null}
  </div>
);

export const TextInput: React.FC<React.InputHTMLAttributes<HTMLInputElement>> = ({
  className,
  ...props
}) => (
  <input
    className={cn(
      'w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm text-forest-900 focus:outline-none focus:ring-2 focus:ring-forest-700 disabled:opacity-55',
      className
    )}
    {...props}
  />
);

export const SelectField: React.FC<React.SelectHTMLAttributes<HTMLSelectElement>> = ({
  className,
  children,
  ...props
}) => (
  <select
    className={cn(
      'w-full px-3 py-2 bg-ivory-100 border border-paper-300 rounded-sm text-sm text-forest-900 focus:outline-none focus:ring-2 focus:ring-forest-700 disabled:opacity-55',
      className
    )}
    {...props}
  >
    {children}
  </select>
);
