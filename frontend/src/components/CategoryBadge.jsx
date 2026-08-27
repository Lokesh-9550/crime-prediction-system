import React from 'react'
import { categoryColor, categoryTint } from '../lib/categories'

// A colour-coded pill for an incident category. The colour is fixed per
// category (see lib/categories) so the same category always reads the same.
export default function CategoryBadge({ category, size }) {
  if (!category) {
    return (
      <span className="badge" style={{ color: '#64748b', background: '#eef1f6' }}>
        Unknown
      </span>
    )
  }
  return (
    <span
      className={size === 'lg' ? 'badge badge-lg' : 'badge'}
      style={{ color: categoryColor(category), background: categoryTint(category) }}
    >
      {category}
    </span>
  )
}
