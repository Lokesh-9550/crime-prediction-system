import React, { useCallback, useEffect, useState } from 'react'
import {
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { fetchModelInfo, fetchStats } from '../api/client'
import StatCard from '../components/StatCard'
import { EmptyState, ErrorState, Loading } from '../components/States'
import { categoryColor } from '../lib/categories'
import { formatDateTime, formatPercent, formatShortDate } from '../lib/format'

const tooltipStyle = {
  borderRadius: 10,
  border: '1px solid #e2e8f0',
  fontSize: 12,
  boxShadow: '0 6px 20px -8px rgba(15,23,41,0.18)',
}

function DistributionChart({ data }) {
  if (!data || data.length === 0) {
    return <EmptyState title="No data yet" message="Predictions will populate this chart." />
  }
  return (
    <div className="chart-box">
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            dataKey="count"
            nameKey="category"
            innerRadius={58}
            outerRadius={92}
            paddingAngle={2}
            stroke="#fff"
            strokeWidth={2}
          >
            {data.map((entry) => (
              <Cell key={entry.category} fill={categoryColor(entry.category)} />
            ))}
          </Pie>
          <Tooltip contentStyle={tooltipStyle} formatter={(value, name) => [value, name]} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  )
}

function DistributionLegend({ data, total }) {
  if (!data || data.length === 0) return null
  return (
    <div style={{ padding: '0 22px 20px', display: 'grid', gap: 8 }}>
      {data.map((entry) => (
        <div
          key={entry.category}
          style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: 13 }}
        >
          <span
            style={{
              width: 10,
              height: 10,
              borderRadius: 3,
              background: categoryColor(entry.category),
              flex: 'none',
            }}
          />
          <span style={{ color: 'var(--ink-2)' }}>{entry.category}</span>
          <span className="spacer" />
          <span className="mono" style={{ color: 'var(--muted)' }}>
            {entry.count} · {total ? formatPercent(entry.count / total, 0) : '0%'}
          </span>
        </div>
      ))}
    </div>
  )
}

function TimeChart({ data }) {
  if (!data || data.length === 0) {
    return <EmptyState title="No data yet" message="Predictions will populate this chart." />
  }
  return (
    <div className="chart-box">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 8, right: 16, bottom: 4, left: -18 }}>
          <CartesianGrid stroke="#eef1f6" vertical={false} />
          <XAxis
            dataKey="date"
            tickFormatter={formatShortDate}
            tick={{ fontSize: 11, fill: '#94a3b8' }}
            tickLine={false}
            axisLine={{ stroke: '#e2e8f0' }}
            minTickGap={24}
          />
          <YAxis
            allowDecimals={false}
            tick={{ fontSize: 11, fill: '#94a3b8' }}
            tickLine={false}
            axisLine={false}
          />
          <Tooltip
            contentStyle={tooltipStyle}
            labelFormatter={(label) => formatShortDate(label)}
            formatter={(value) => [value, 'Incidents']}
          />
          <Line
            type="monotone"
            dataKey="count"
            stroke="#3b5bdb"
            strokeWidth={2.4}
            dot={false}
            activeDot={{ r: 4 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

function ModelPanel({ model, accuracy }) {
  if (!model || model.available === false) {
    return (
      <EmptyState
        title="Model details unavailable"
        message="The model may still be training on first boot. Refresh in a moment."
      />
    )
  }

  const perClass = model.per_class || {}
  const labels = Object.keys(perClass)

  return (
    <div className="card-pad" style={{ display: 'grid', gap: 22 }}>
      <dl className="kv">
        <dt>Model type</dt>
        <dd>{model.model_type || '--'}</dd>
        <dt>Test accuracy</dt>
        <dd>{formatPercent(accuracy)}</dd>
        <dt>Dataset size</dt>
        <dd>{model.dataset_size ?? '--'}</dd>
        <dt>Train / test split</dt>
        <dd>
          {model.train_size ?? '--'} / {model.test_size ?? '--'}
        </dd>
        <dt>Vocabulary features</dt>
        <dd>{model.n_features ?? '--'}</dd>
        <dt>Trained at</dt>
        <dd>{formatDateTime(model.trained_at)}</dd>
      </dl>

      {labels.length > 0 && (
        <div className="table-wrap">
          <table className="table perclass">
            <thead>
              <tr>
                <th>Category</th>
                <th>Precision</th>
                <th>Recall</th>
                <th>F1</th>
                <th>Support</th>
              </tr>
            </thead>
            <tbody>
              {labels.map((label) => (
                <tr key={label}>
                  <td>
                    <span
                      style={{
                        display: 'inline-block',
                        width: 8,
                        height: 8,
                        borderRadius: 2,
                        marginRight: 8,
                        background: categoryColor(label),
                      }}
                    />
                    {label}
                  </td>
                  <td className="td-mono">{perClass[label].precision?.toFixed(2)}</td>
                  <td className="td-mono">{perClass[label].recall?.toFixed(2)}</td>
                  <td className="td-mono">{perClass[label].f1?.toFixed(2)}</td>
                  <td className="td-mono">{perClass[label].support}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default function DashboardView() {
  const [stats, setStats] = useState(null)
  const [model, setModel] = useState(null)
  const [status, setStatus] = useState('loading')
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    setStatus('loading')
    setError('')
    try {
      const [statsData, modelData] = await Promise.all([fetchStats(), fetchModelInfo()])
      setStats(statsData)
      setModel(modelData)
      setStatus('done')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  if (status === 'loading') {
    return (
      <div className="fade-in">
        <Header />
        <Loading label="Loading dashboard..." />
      </div>
    )
  }

  if (status === 'error') {
    return (
      <div className="fade-in">
        <Header />
        <ErrorState message={error} onRetry={load} />
      </div>
    )
  }

  const accuracy =
    stats?.model_accuracy != null ? stats.model_accuracy : model?.accuracy ?? null
  const distribution = stats?.category_distribution || []
  const overTime = stats?.incidents_over_time || []
  const categoryCount = model?.categories?.length ?? distribution.length

  return (
    <div className="fade-in">
      <Header />

      <div className="grid grid-stats" style={{ marginBottom: 20 }}>
        <StatCard label="Total incidents" value={stats?.total_incidents ?? 0} />
        <StatCard label="Model accuracy" value={formatPercent(accuracy)} accent />
        <StatCard label="Categories" value={categoryCount} />
        <StatCard label="Vocabulary" value={model?.n_features ?? '--'} sub="TF-IDF features" />
      </div>

      <div className="grid grid-2" style={{ marginBottom: 20 }}>
        <section className="card">
          <div className="card-head">
            <span className="card-title">Category distribution</span>
          </div>
          <DistributionChart data={distribution} />
          <DistributionLegend data={distribution} total={stats?.total_incidents} />
        </section>

        <section className="card">
          <div className="card-head">
            <span className="card-title">Incidents over time</span>
          </div>
          <TimeChart data={overTime} />
        </section>
      </div>

      <section className="card">
        <div className="card-head">
          <span className="card-title">Model</span>
          <span className="eyebrow">TF-IDF + Logistic Regression</span>
        </div>
        <ModelPanel model={model} accuracy={accuracy} />
      </section>
    </div>
  )
}

function Header() {
  return (
    <header className="page-head">
      <div className="eyebrow">Dashboard</div>
      <h1 className="page-title">Overview</h1>
      <p className="page-lead">
        Live view of stored incidents and the trained model&apos;s performance.
      </p>
    </header>
  )
}
