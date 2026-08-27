// Category metadata: a distinct hue per incident category, used consistently
// across badges, charts and confidence bars so a category always "reads" the
// same colour throughout the app.

export const CATEGORIES = [
  'Theft',
  'Burglary',
  'Assault',
  'Vandalism',
  'Fraud',
  'Drug Offense',
  'Traffic Incident',
  'Robbery',
]

export const CATEGORY_META = {
  Theft: { color: '#2563eb', tint: '#e8effd' },
  Burglary: { color: '#7c3aed', tint: '#f0e9fd' },
  Assault: { color: '#dc2626', tint: '#fce9e9' },
  Vandalism: { color: '#ea580c', tint: '#fdece1' },
  Fraud: { color: '#0891b2', tint: '#e2f4f8' },
  'Drug Offense': { color: '#16a34a', tint: '#e5f5ec' },
  'Traffic Incident': { color: '#ca8a04', tint: '#f8f0da' },
  Robbery: { color: '#db2777', tint: '#fce7f1' },
}

const FALLBACK = { color: '#64748b', tint: '#eef1f6' }

export function categoryColor(name) {
  return (CATEGORY_META[name] || FALLBACK).color
}

export function categoryTint(name) {
  return (CATEGORY_META[name] || FALLBACK).tint
}
