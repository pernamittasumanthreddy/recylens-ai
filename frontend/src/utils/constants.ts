export const MAX_UPLOAD_SIZE_MB = 15;
export const MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024;
export const ALLOWED_IMAGE_EXTENSIONS = ['jpg', 'jpeg', 'png', 'webp'] as const;

export const CATEGORY_LABELS: Record<string, string> = {
  plastic: 'Plastic',
  metals: 'Metals',
  paper: 'Paper & Cardboard',
  glass: 'Glass',
  electronic_waste: 'Electronic Waste',
  other_recyclables: 'Other Recyclables',
};

export const CATEGORY_COLORS: Record<string, string> = {
  plastic: '#2F6F5E',
  metals: '#B8734A',
  paper: '#8E7351',
  glass: '#4E7A74',
  electronic_waste: '#1F4B3E',
  other_recyclables: '#5D6659',
};

export const QUALITY_GRADE_THRESHOLDS = [
  { grade: 'premium', min: 85, max: 100, multiplier: 1.0 },
  { grade: 'good', min: 70, max: 84, multiplier: 0.88 },
  { grade: 'average', min: 50, max: 69, multiplier: 0.72 },
  { grade: 'low', min: 25, max: 49, multiplier: 0.48 },
  { grade: 'rejected', min: 0, max: 24, multiplier: 0.1 },
] as const;
