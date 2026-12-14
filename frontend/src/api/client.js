const NETWORK_MESSAGE = 'ไม่สามารถเชื่อมต่อเซิร์ฟเวอร์ได้ กรุณาลองใหม่อีกครั้ง'

export class ApiError extends Error {
  constructor(message, { code, status } = {}) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.status = status
  }
}

async function request(path, init = {}) {
  let response
  try {
    response = await fetch(path, init)
  } catch {
    throw new ApiError(NETWORK_MESSAGE, { code: 'network', status: 0 })
  }
  if (response.status === 204) return undefined

  let body = null
  try {
    body = await response.json()
  } catch {
    body = null
  }
  if (!response.ok) {
    const detail = body && typeof body.detail === 'object' ? body.detail : null
    if (detail?.message) {
      throw new ApiError(detail.message, { code: detail.code, status: response.status })
    }
    throw new ApiError(NETWORK_MESSAGE, { code: 'network', status: response.status })
  }
  return body
}

export function analyzeImage(file) {
  const form = new FormData()
  form.append('file', file)
  return request('/api/analyze', { method: 'POST', body: form })
}

export function saveAnalysis(id) {
  return request(`/api/history/${id}/save`, { method: 'POST' })
}

export function listHistory(limit) {
  return request(limit ? `/api/history?limit=${limit}` : '/api/history')
}

export function getAnalysis(id) {
  return request(`/api/history/${id}`)
}

export function deleteAnalysis(id) {
  return request(`/api/history/${id}`, { method: 'DELETE' })
}
