const BASE_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')

export function createApi(token, onUnauthorized) {
  return async function api(path, { method = 'GET', body, blob = false } = {}) {
    const headers = token ? { Authorization: `Bearer ${token}` } : {}
    if (body !== undefined && !(body instanceof FormData)) headers['Content-Type'] = 'application/json'

    let response
    try {
      response = await fetch(BASE_URL + path, {
        method,
        headers,
        body: body === undefined ? undefined : body instanceof FormData ? body : JSON.stringify(body),
      })
    } catch {
      throw new Error('Cannot connect to CareerPath. Make sure the backend is running.')
    }

    if (!response.ok) {
      if (response.status === 401 && token) onUnauthorized?.()
      let detail
      try { detail = (await response.json()).detail } catch { /* Non-JSON response */ }
      const message = Array.isArray(detail) ? detail.map(item => item.msg).join('; ') : detail
      throw new Error(typeof message === 'string' ? message : `Request failed (${response.status})`)
    }
    if (blob) return response.blob()
    if (response.status === 204) return null
    return response.json()
  }
}

export function downloadFile(file, filename) {
  const url = URL.createObjectURL(file)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export function safeUrl(value) {
  try {
    const url = new URL(value)
    return ['https:', 'http:'].includes(url.protocol) ? url.href : null
  } catch { return null }
}
