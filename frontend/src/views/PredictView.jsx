import React, { useState } from 'react'
import { predictIncident } from '../api/client'
import CategoryBadge from '../components/CategoryBadge'
import ConfidenceBar from '../components/ConfidenceBar'
import ProbabilityChart from '../components/ProbabilityChart'
import { EmptyState, ErrorState, Loading } from '../components/States'
import { IconPredict } from '../components/icons'
import { categoryColor } from '../lib/categories'

// Click-to-fill examples spanning several categories.
const EXAMPLES = [
  'A suspect smashed a car window on Oak Street and stole a laptop from the back seat.',
  'The homeowner returned to find the back door forced open and jewelry missing from the bedroom.',
  'Two people got into a fistfight outside a bar and one person was punched and injured.',
  'Someone spray-painted graffiti across the wall of the community center overnight.',
  'The victim noticed several unauthorized charges on their credit card after a suspicious email.',
  'A convenience store was held up at gunpoint and the suspect fled with cash from the register.',
]

export default function PredictView() {
  const [description, setDescription] = useState('')
  const [location, setLocation] = useState('')
  const [occurredAt, setOccurredAt] = useState('')
  const [status, setStatus] = useState('idle') // idle | loading | done | error
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const canSubmit = description.trim().length > 0 && status !== 'loading'

  async function runPrediction(e) {
    if (e) e.preventDefault()
    if (!description.trim()) return
    setStatus('loading')
    setError('')
    try {
      const data = await predictIncident({
        description: description.trim(),
        location: location.trim() || undefined,
        occurred_at: occurredAt || undefined,
        persist: true,
      })
      setResult(data)
      setStatus('done')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
  }

  return (
    <div className="fade-in">
      <header className="page-head">
        <div className="eyebrow">Predict</div>
        <h1 className="page-title">Classify an incident report</h1>
        <p className="page-lead">
          Paste a free-text incident description. The model applies the same NLP
          pipeline it was trained on and returns the most likely category with a
          full probability breakdown.
        </p>
      </header>

      <div className="grid grid-2">
        {/* --- Input ------------------------------------------------------ */}
        <section className="card card-pad">
          <form onSubmit={runPrediction}>
            <div className="field">
              <label className="field-label" htmlFor="description">
                Incident description
              </label>
              <textarea
                id="description"
                className="textarea"
                placeholder="e.g. A suspect broke into a parked car and took a backpack from the seat..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
            </div>

            <div className="field-row">
              <div className="field">
                <label className="field-label" htmlFor="location">
                  Location <span className="hint">(optional)</span>
                </label>
                <input
                  id="location"
                  className="input"
                  placeholder="5th Avenue"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                />
              </div>
              <div className="field">
                <label className="field-label" htmlFor="occurred">
                  Occurred at <span className="hint">(optional)</span>
                </label>
                <input
                  id="occurred"
                  type="datetime-local"
                  className="input"
                  value={occurredAt}
                  onChange={(e) => setOccurredAt(e.target.value)}
                />
              </div>
            </div>

            <button type="submit" className="btn btn-primary" disabled={!canSubmit}>
              <IconPredict width="17" height="17" />
              {status === 'loading' ? 'Analyzing...' : 'Run prediction'}
            </button>
          </form>

          <div style={{ marginTop: 22 }}>
            <div className="eyebrow" style={{ marginBottom: 10 }}>
              Try an example
            </div>
            <div className="chips">
              {EXAMPLES.map((text, i) => (
                <button
                  key={i}
                  type="button"
                  className="chip"
                  onClick={() => setDescription(text)}
                  title={text}
                >
                  {text.split(' ').slice(0, 5).join(' ')}...
                </button>
              ))}
            </div>
          </div>
        </section>

        {/* --- Result ----------------------------------------------------- */}
        <section className="card card-pad">
          {status === 'idle' && (
            <EmptyState
              title="No prediction yet"
              message="Describe an incident and run the model to see the predicted category and confidence."
              icon={<IconPredict width="22" height="22" />}
            />
          )}

          {status === 'loading' && <Loading label="Running the model..." />}

          {status === 'error' && <ErrorState message={error} onRetry={runPrediction} />}

          {status === 'done' && result && (
            <div className="result fade-in">
              <div className="result-hero">
                <div className="eyebrow">Predicted category</div>
                <div
                  className="result-cat"
                  style={{ color: categoryColor(result.predicted_category) }}
                >
                  <span
                    className="result-swatch"
                    style={{ background: categoryColor(result.predicted_category) }}
                  />
                  {result.predicted_category}
                </div>
                <ConfidenceBar
                  value={result.confidence}
                  category={result.predicted_category}
                />
                {result.persisted && result.incident_id != null && (
                  <div className="inline-note">
                    Saved to incidents (#{result.incident_id})
                  </div>
                )}
              </div>

              <div>
                <div className="eyebrow" style={{ marginBottom: 6 }}>
                  Probability breakdown
                </div>
                <ProbabilityChart probabilities={result.probabilities} />
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  )
}
