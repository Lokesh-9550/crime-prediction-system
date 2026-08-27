import React from 'react'
import {
  Bar,
  BarChart,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { categoryColor } from '../lib/categories'
import { formatPercent } from '../lib/format'

// Ranked probability breakdown as a horizontal bar chart (recharts). Each bar
// is coloured by its category so it matches badges elsewhere.
export default function ProbabilityChart({ probabilities }) {
  const data = (probabilities || []).map((p) => ({
    category: p.category,
    probability: p.probability,
  }))

  const height = Math.max(200, data.length * 40)

  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data} layout="vertical" margin={{ top: 4, right: 46, bottom: 4, left: 8 }}>
        <XAxis type="number" domain={[0, 1]} hide />
        <YAxis
          type="category"
          dataKey="category"
          width={120}
          tickLine={false}
          axisLine={false}
          tick={{ fontSize: 12, fill: '#33415c' }}
        />
        <Tooltip
          formatter={(value) => [formatPercent(value, 1), 'Probability']}
          cursor={{ fill: 'rgba(15,23,41,0.04)' }}
          contentStyle={{
            borderRadius: 10,
            border: '1px solid #e2e8f0',
            fontSize: 12,
            boxShadow: '0 6px 20px -8px rgba(15,23,41,0.18)',
          }}
        />
        <Bar dataKey="probability" radius={[0, 6, 6, 0]} isAnimationActive={true}>
          {data.map((entry) => (
            <Cell key={entry.category} fill={categoryColor(entry.category)} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}
