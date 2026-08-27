import React from 'react'
import { IconDashboard, IconIncidents, IconPredict, IconShield } from './icons'

const NAV = [
  { key: 'predict', label: 'Predict', Icon: IconPredict },
  { key: 'incidents', label: 'Incidents', Icon: IconIncidents },
  { key: 'dashboard', label: 'Dashboard', Icon: IconDashboard },
]

function statusMeta(health) {
  if (!health) return { cls: '', text: 'Checking...' }
  if (health.status === 'ok') return { cls: 'ok', text: 'All systems go' }
  if (health.db === 'down') return { cls: 'down', text: 'Database down' }
  return { cls: 'warn', text: 'Degraded' }
}

function NavList({ active, onNavigate }) {
  return (
    <nav className="nav">
      <div className="nav-label">Workspace</div>
      {NAV.map(({ key, label, Icon }) => (
        <button
          key={key}
          type="button"
          className={key === active ? 'nav-item active' : 'nav-item'}
          onClick={() => onNavigate(key)}
          aria-current={key === active ? 'page' : undefined}
        >
          <Icon />
          <span>{label}</span>
        </button>
      ))}
    </nav>
  )
}

export default function Sidebar({ active, onNavigate, health }) {
  const status = statusMeta(health)
  return (
    <aside className="rail">
      <div className="brand">
        <div className="brand-mark">
          <IconShield />
        </div>
        <div>
          <div className="brand-name">Crime Insight</div>
          <div className="brand-sub">Incident Intelligence</div>
        </div>
      </div>

      <NavList active={active} onNavigate={onNavigate} />

      <div className="rail-foot">
        <div className="status">
          <span className={status.cls ? `dot ${status.cls}` : 'dot'} />
          <span className="status-text">
            API&nbsp;<b>{status.text}</b>
            {health ? ` · model ${health.model_loaded ? 'loaded' : 'offline'}` : ''}
          </span>
        </div>
      </div>
    </aside>
  )
}

// Compact top bar shown on small screens (the rail is hidden there).
export function TopBar({ active, onNavigate }) {
  return (
    <div className="topbar">
      <div className="brand">
        <div className="brand-mark">
          <IconShield />
        </div>
        <div className="brand-name">Crime Insight</div>
      </div>
      <NavList active={active} onNavigate={onNavigate} />
    </div>
  )
}
