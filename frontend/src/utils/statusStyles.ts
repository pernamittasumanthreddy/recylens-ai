export function confidenceBadgeVariant(band: string): 'lime' | 'copper' | 'danger' | 'sage' {
  switch (band.toLowerCase()) {
    case 'high':
      return 'lime';
    case 'moderate':
      return 'copper';
    case 'low':
      return 'danger';
    default:
      return 'sage';
  }
}

export function batchStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    intake: 'Intake',
    sorting: 'Sorting & Cleaning',
    graded: 'Graded & Ready',
    baled: 'Baled',
    dispatched: 'Dispatched',
    sold: 'Sold',
  };
  return labels[status] || status;
}
