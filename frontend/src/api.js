const BASE = '/api'

async function request(path, opts = {}) {
  const res = await fetch(BASE + path, opts)
  if (!res.ok) {
    const msg = await res.text().catch(() => res.statusText)
    throw new Error(msg)
  }
  return res.json()
}

export const processText = (text) =>
  request('/process', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  })

export const getGraph = () => request('/graph')

export const deleteNode = (id) => request(`/nodes/${id}`, { method: 'DELETE' })

export const searchNodes = (q) => request(`/search?q=${encodeURIComponent(q)}`)
