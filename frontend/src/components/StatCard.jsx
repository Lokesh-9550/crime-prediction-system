import React from 'react'

// A single dashboard statistic: mono value with an eyebrow label.
export default function StatCard({ label, value, sub, accent }) {
  return (
    <div className="card stat">
      <div className="eyebrow">{label}</div>
      <div className={accent ? 'stat-value stat-accent' : 'stat-value'}>{value}</div>
      {sub && <div className="stat-sub">{sub}</div>}
    </div>
  )
}
