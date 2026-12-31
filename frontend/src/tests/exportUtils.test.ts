import { describe, expect, it } from 'vitest';
import { escapeCsvCell, formatRelativeTime } from '../utils/exportUtils';

describe('exportUtils', () => {
  it('escapes formula injection prefixes and commas safely', () => {
    expect(escapeCsvCell('=SUM(A1:A2)')).toBe("'=SUM(A1:A2)");
    expect(escapeCsvCell('Copper, Bright')).toBe('"Copper, Bright"');
  });

  it('formats relative time cleanly', () => {
    const now = new Date('2026-01-01T12:00:00Z').getTime();
    expect(formatRelativeTime('2026-01-01T11:55:00Z', now)).toBe('5m ago');
    expect(formatRelativeTime('2026-01-01T09:00:00Z', now)).toBe('3h ago');
    expect(formatRelativeTime('2025-12-30T12:00:00Z', now)).toBe('2d ago');
  });
});
