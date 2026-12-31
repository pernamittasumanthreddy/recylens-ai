import { describe, expect, it } from 'vitest';
import { batchStatusLabel, confidenceBadgeVariant } from '../utils/statusStyles';

describe('statusStyles', () => {
  it('maps confidence bands accurately', () => {
    expect(confidenceBadgeVariant('high')).toBe('lime');
    expect(confidenceBadgeVariant('moderate')).toBe('copper');
    expect(confidenceBadgeVariant('low')).toBe('danger');
  });

  it('formats material batch lifecycle labels', () => {
    expect(batchStatusLabel('sorting')).toBe('Sorting & Cleaning');
    expect(batchStatusLabel('graded')).toBe('Graded & Ready');
  });
});
