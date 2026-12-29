interface StatusBadgeProps {
  status: string
}

export default function StatusBadge({ status }: StatusBadgeProps) {
  const normalized = status.toLowerCase()

  const styles: Record<string, string> = {
    pending: 'bg-amber-100 text-amber-800',
    delivered: 'bg-green-100 text-green-800',
    in_transit: 'bg-blue-100 text-blue-800',
    cancelled: 'bg-red-100 text-red-800',
    active: 'bg-green-100 text-green-800',
    inactive: 'bg-slate-100 text-slate-700',
  }

  const labels: Record<string, string> = {
    pending: 'En attente',
    delivered: 'Livré',
    in_transit: 'En transit',
    cancelled: 'Annulé',
    active: 'Actif',
    inactive: 'Inactif',
  }

  return (
    <span
      className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ${
        styles[normalized] ?? 'bg-slate-100 text-slate-700'
      }`}
    >
      {labels[normalized] ?? status}
    </span>
  )
}