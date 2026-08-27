import React, { useEffect, useState } from 'react'
import Sidebar, { TopBar } from './components/Sidebar'
import { fetchHealth } from './api/client'
import PredictView from './views/PredictView'
import IncidentsView from './views/IncidentsView'
import DashboardView from './views/DashboardView'

export default function App() {
  const [view, setView] = useState('predict')
  const [health, setHealth] = useState(null)

  // Poll the health endpoint so the rail shows live API/model status.
  useEffect(() => {
    let alive = true
    const load = () => {
      fetchHealth()
        .then((h) => alive && setHealth(h))
        .catch(() => alive && setHealth({ status: 'down', db: 'down', model_loaded: false }))
    }
    load()
    const id = setInterval(load, 20000)
    return () => {
      alive = false
      clearInterval(id)
    }
  }, [])

  return (
    <div className="app-shell">
      <Sidebar active={view} onNavigate={setView} health={health} />
      <TopBar active={view} onNavigate={setView} />
      <main className="content">
        {view === 'predict' && <PredictView />}
        {view === 'incidents' && <IncidentsView />}
        {view === 'dashboard' && <DashboardView />}
      </main>
    </div>
  )
}
