import { describe, expect, it } from 'vitest';
import {
  convertWeightToKg,
  formatCurrency,
  formatPercent,
  formatWeight,
} from '../utils/formatters';

describe('RecycLens formatting and unit utilities', () => {
  it('converts grams, kilograms, and metric tonnes to kg accurately', () => {
    expect(convertWeightToKg(500, 'g')).toBe(0.5);
    expect(convertWeightToKg(12.5, 'kg')).toBe(12.5);
    expect(convertWeightToKg(2.4, 't')).toBe(2400);
  });

  it('formats currency, weights, and percentages cleanly', () => {
    expect(formatCurrency(1234.5)).toBe('$1,234.50');
    expect(formatWeight(0.45)).toBe('450 g');
    expect(formatWeight(45)).toBe('45 kg');
    expect(formatWeight(1500)).toBe('1.50 t');
    expect(formatPercent(87.34)).toBe('87.3%');
  });
});
