import React from 'react'
import { IconAlert, IconInbox } from './icons'

export function Loading({ label = 'Loading...' }) {
  return (
    <div className="state">
      <div className="spinner" aria-hidden="true" />
      <div>{label}</div>
    </div>
  )
}

export function EmptyState({ title, message, icon, children }) {
  return (
    <div className="state">
      <div className="state-icon">{icon || <IconInbox width="22" height="22" />}</div>
      <div className="state-title">{title}</div>
      {message && <div>{message}</div>}
      {children}
    </div>
  )
}

export function ErrorState({ message, onRetry }) {
  return (
    <div className="state error">
      <div className="state-icon">
        <IconAlert width="22" height="22" />
      </div>
      <div className="state-title">Something went wrong</div>
      <div>{message || 'Please try again.'}</div>
      {onRetry && (
        <button type="button" className="btn btn-ghost" onClick={onRetry}>
          Try again
        </button>
      )}
    </div>
  )
}
