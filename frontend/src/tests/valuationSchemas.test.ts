import { describe, expect, it } from 'vitest';
import { analysisInputSchema } from '../utils/valuationSchemas';

describe('analysisInputSchema', () => {
  it('accepts valid metric analysis inputs', () => {
    const ok = analysisInputSchema.safeParse({
      weight_value: 25,
      weight_unit: 'kg',
      packaging_weight_kg: 1.5,
      item_count: 10,
      contamination_pct: 8,
      moisture_level: 5,
      estimated_purity_pct: 90,
    });
    expect(ok.success).toBe(true);
  });

  it('rejects packaging weight exceeding gross weight', () => {
    const bad = analysisInputSchema.safeParse({
      weight_value: 500,
      weight_unit: 'g',
      packaging_weight_kg: 1.0,
      item_count: 2,
      contamination_pct: 5,
      moisture_level: 5,
      estimated_purity_pct: 90,
    });
    expect(bad.success).toBe(false);
  });
});
