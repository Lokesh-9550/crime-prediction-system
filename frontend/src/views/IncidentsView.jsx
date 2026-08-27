import React, { useCallback, useEffect, useState } from 'react'
import { fetchIncidents } from '../api/client'
import CategoryBadge from '../components/CategoryBadge'
import { EmptyState, ErrorState, Loading } from '../components/States'
import { categoryColor, CATEGORIES } from '../lib/categories'
import { formatDateTime, formatPercent, truncate } from '../lib/format'

export default function IncidentsView() {
  const [incidents, setIncidents] = useState([])
  const [count, setCount] = useState(0)
  const [category, setCategory] = useState('')
  const [status, setStatus] = useState('loading') // loading | done | error
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    setStatus('loading')
    setError('')
    try {
      const data = await fetchIncidents({ limit: 100, category: category || undefined })
      setIncidents(data.incidents || [])
      setCount(data.count || 0)
      setStatus('done')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
  }, [category])

  useEffect(() => {
    load()
  }, [load])

  return (
    <div className="fade-in">
      <header className="page-head">
        <div className="eyebrow">Incidents</div>
        <h1 className="page-title">Incident log</h1>
        <p className="page-lead">
          Every prediction is stored here with its category, confidence and
          metadata. Filter by category to focus the list.
        </p>
      </header>

      <div className="card">
        <div className="card-head">
          <div className="toolbar">
            <label className="field-label" htmlFor="filter">
              Category
            </label>
            <select
              id="filter"
              className="select"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
            >
              <option value="">All categories</option>
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>
          <span className="count-pill">
            {status === 'done' ? `${count} shown` : '...'}
          </span>
        </div>

        {status === 'loading' && <Loading label="Loading incidents..." />}
        {status === 'error' && <ErrorState message={error} onRetry={load} />}

        {status === 'done' && incidents.length === 0 && (
          <EmptyState
            title="No incidents yet"
            message={
              category
                ? `No incidents predicted as "${category}".`
                : 'Run a prediction to add the first incident.'
            }
          />
        )}

        {status === 'done' && incidents.length > 0 && (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Description</th>
                  <th>Category</th>
                  <th>Confidence</th>
                  <th>Location</th>
                  <th>Occurred</th>
                </tr>
              </thead>
              <tbody>
                {incidents.map((incident) => (
                  <tr key={incident.id}>
                    <td className="td-desc">{truncate(incident.description, 140)}</td>
                    <td>
                      <CategoryBadge category={incident.predicted_category} />
                    </td>
                    <td>
                      <div className="conf-cell">
                        <div className="meter-track slim">
                          <div
                            className="meter-fill"
                            style={{
                              width: `${Math.round((incident.confidence || 0) * 100)}%`,
                              background: categoryColor(incident.predicted_category),
                            }}
                          />
                        </div>
                        <span className="conf-num">
                          {formatPercent(incident.confidence, 0)}
                        </span>
                      </div>
                    </td>
                    <td className="td-mono">{incident.location || '--'}</td>
                    <td className="td-mono">
                      {formatDateTime(incident.occurred_at || incident.created_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
