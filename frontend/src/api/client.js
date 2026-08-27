import axios from 'axios'

// baseURL resolves to "/api" in every environment:
//   * dev  -> Vite proxies /api to http://localhost:8002
//   * prod -> nginx reverse-proxies /api to the backend container
const baseURL = import.meta.env.VITE_API_BASE_URL || '/api'

const api = axios.create({
  baseURL,
  timeout: 20000,
  headers: { 'Content-Type': 'application/json' },
})

// Normalise error messages so views can show a helpful string.
function toError(err) {
  const data = err?.response?.data
  const message =
    data?.error?.message ||
    data?.message ||
    err?.message ||
    'Something went wrong. Please try again.'
  return new Error(message)
}

export async function predictIncident(payload) {
  try {
    const { data } = await api.post('/predict', payload)
    return data
  } catch (err) {
    throw toError(err)
  }
}

export async function fetchIncidents(params = {}) {
  try {
    const { data } = await api.get('/incidents', { params })
    return data
  } catch (err) {
    throw toError(err)
  }
}

export async function createIncident(payload) {
  try {
    const { data } = await api.post('/incidents', payload)
    return data
  } catch (err) {
    throw toError(err)
  }
}

export async function fetchStats() {
  try {
    const { data } = await api.get('/stats')
    return data
  } catch (err) {
    throw toError(err)
  }
}

export async function fetchModelInfo() {
  try {
    const { data } = await api.get('/model/info')
    return data
  } catch (err) {
    throw toError(err)
  }
}

export async function fetchHealth() {
  try {
    const { data } = await api.get('/health')
    return data
  } catch (err) {
    throw toError(err)
  }
}

export default api
