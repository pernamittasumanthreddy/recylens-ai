import React, { useEffect } from 'react';
import { X } from 'lucide-react';
import { Button } from './index';

interface ModalProps {
  open: boolean;
  title: string;
  subtitle?: string;
  onClose: () => void;
  children: React.ReactNode;
  maxWidth?: string;
}

export const Modal: React.FC<ModalProps> = ({
  open,
  title,
  subtitle,
  onClose,
  children,
  maxWidth = 'max-w-xl',
}) => {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-[90] flex items-center justify-center p-4 bg-forest-950/65 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
      aria-label={title}
      onClick={onClose}
    >
      <div
        className={`w-full ${maxWidth} bg-ivory-50 border border-paper-300 rounded-sm shadow-lab overflow-hidden`}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="px-5 py-4 border-b border-paper-200 flex items-start justify-between gap-3 bg-ivory-200/70">
          <div>
            <h2 className="font-display text-xl font-semibold text-forest-900">{title}</h2>
            {subtitle && <p className="text-xs text-sage-600 mt-0.5">{subtitle}</p>}
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close modal"
            className="p-1 text-sage-600 hover:text-forest-900 rounded-sm"
          >
            <X className="h-4.5 w-4.5" />
          </button>
        </div>
        <div className="p-5 max-h-[78vh] overflow-y-auto">{children}</div>
      </div>
    </div>
  );
};

export const ConfirmDialog: React.FC<{
  open: boolean;
  title: string;
  description: string;
  confirmLabel?: string;
  loading?: boolean;
  onCancel: () => void;
  onConfirm: () => void;
}> = ({
  open,
  title,
  description,
  confirmLabel = 'Confirm',
  loading = false,
  onCancel,
  onConfirm,
}) => (
  <Modal open={open} title={title} onClose={onCancel} maxWidth="max-w-md">
    <p className="text-sm text-charcoal-700 leading-relaxed">{description}</p>
    <div className="flex justify-end gap-2.5 mt-6">
      <Button variant="outline" size="sm" onClick={onCancel}>
        Cancel
      </Button>
      <Button variant="danger" size="sm" loading={loading} onClick={onConfirm}>
        {confirmLabel}
      </Button>
    </div>
  </Modal>
);
