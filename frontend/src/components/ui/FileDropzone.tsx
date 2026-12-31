import React, { useState } from 'react';
import { Upload } from 'lucide-react';
import { ALLOWED_IMAGE_EXTENSIONS, MAX_UPLOAD_SIZE_BYTES } from '../../utils/constants';

interface DropzoneProps {
  previewUrl: string | null;
  filename?: string;
  onSelect: (file: File) => void;
  onError?: (msg: string) => void;
}

export const FileDropzone: React.FC<DropzoneProps> = ({
  previewUrl,
  filename,
  onSelect,
  onError,
}) => {
  const [dragging, setDragging] = useState(false);

  const validateAndEmit = (file: File | undefined | null) => {
    if (!file) return;
    const ext = file.name.split('.').pop()?.toLowerCase() || '';
    if (!ALLOWED_IMAGE_EXTENSIONS.includes(ext as (typeof ALLOWED_IMAGE_EXTENSIONS)[number])) {
      onError?.(`Unsupported format ".${ext}". Use JPG, JPEG, PNG, or WEBP.`);
      return;
    }
    if (file.size > MAX_UPLOAD_SIZE_BYTES) {
      onError?.('File exceeds the 15 MB local upload limit.');
      return;
    }
    onSelect(file);
  };

  return (
    <label
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        validateAndEmit(e.dataTransfer.files?.[0]);
      }}
      className={`group relative flex flex-col items-center justify-center min-h-[220px] border-2 border-dashed rounded-sm cursor-pointer overflow-hidden transition-colors ${
        dragging
          ? 'border-limepulse-500 bg-limepulse-400/10'
          : 'border-paper-300 hover:border-forest-700 bg-ivory-100'
      }`}
    >
      <input
        type="file"
        accept=".jpg,.jpeg,.png,.webp"
        className="sr-only"
        onChange={(e) => validateAndEmit(e.target.files?.[0])}
      />
      {previewUrl ? (
        <>
          <img src={previewUrl} alt="Upload preview" className="h-56 w-full object-cover" />
          <div className="absolute inset-x-0 bottom-0 bg-forest-950/80 text-ivory-50 px-3 py-2 flex items-center justify-between text-xs">
            <span className="truncate font-mono">{filename || 'specimen'}</span>
            <span className="text-limepulse-300 shrink-0 ml-2">Replace</span>
          </div>
        </>
      ) : (
        <div className="text-center p-6">
          <div className="h-12 w-12 mx-auto rounded-sm bg-sage-100 border border-sage-200 flex items-center justify-center text-forest-700 mb-3">
            <Upload className="h-5 w-5" />
          </div>
          <p className="text-sm font-medium text-forest-900">Drop image or click to browse</p>
          <p className="text-xs text-sage-600 mt-1">JPG, PNG, WEBP up to 15 MB &bull; Stored locally</p>
        </div>
      )}
    </label>
  );
};
