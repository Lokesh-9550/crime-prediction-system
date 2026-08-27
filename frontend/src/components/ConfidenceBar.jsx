import React from 'react'
import { categoryColor } from '../lib/categories'
import { formatPercent } from '../lib/format'

// A confidence meter. Fill colour follows the predicted category when given,
// otherwise the brand primary.
export default function ConfidenceBar({ value, category, slim, showLabel = true }) {
  const pct = Math.max(0, Math.min(1, Number(value) || 0))
  const color = category ? categoryColor(category) : 'var(--primary)'
  return (
    <div className="meter">
      {showLabel && (
        <div className="meter-top">
          <span className="meter-label">Model confidence</span>
          <span className="meter-value">{formatPercent(pct)}</span>
        </div>
      )}
      <div className={slim ? 'meter-track slim' : 'meter-track'}>
        <div className="meter-fill" style={{ width: `${pct * 100}%`, background: color }} />
      </div>
    </div>
  )
}
