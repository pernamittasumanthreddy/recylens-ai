import { z } from 'zod';
import { convertWeightToKg } from './formatters';

export const analysisInputSchema = z
  .object({
    weight_value: z.number().positive('Weight must be greater than zero.'),
    weight_unit: z.enum(['g', 'kg', 't']),
    packaging_weight_kg: z.number().min(0, 'Packaging weight cannot be negative.'),
    item_count: z.number().int().min(1, 'At least 1 item required.'),
    contamination_pct: z.number().min(0).max(100),
    moisture_level: z.number().min(0).max(100),
    estimated_purity_pct: z.number().min(0).max(100),
  })
  .refine(
    (d) => d.packaging_weight_kg < convertWeightToKg(d.weight_value, d.weight_unit),
    {
      message: 'Packaging weight must be strictly less than gross weight.',
      path: ['packaging_weight_kg'],
    }
  );
