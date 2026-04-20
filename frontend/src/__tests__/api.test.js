import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { processText, getGraph, deleteNode, searchNodes } from '../api'

const GRAPH = { nodes: [], edges: [] }

function mockFetch(body, status = 200) {
  return vi.fn().mockResolvedValue({
    ok: status >= 200 && status < 300,
    status,
    json: () => Promise.resolve(body),
    text: () => Promise.resolve(JSON.stringify(body)),
  })
}

beforeEach(() => { vi.stubGlobal('fetch', undefined) })
afterEach(() => { vi.unstubAllGlobals() })

describe('processText', () => {
  it('POSTs to /api/process with the text and returns the response', async () => {
    const payload = { nodes_added: [], edges_added: [], graph: GRAPH }
    vi.stubGlobal('fetch', mockFetch(payload))

    const result = await processText('Alice works at Acme')

    const [url, opts] = fetch.mock.calls[0]
    expect(url).toBe('/api/process')
    expect(opts.method).toBe('POST')
    expect(JSON.parse(opts.body)).toEqual({ text: 'Alice works at Acme' })
    expect(result).toEqual(payload)
  })

  it('throws when the server returns a non-ok status', async () => {
    vi.stubGlobal('fetch', mockFetch({ detail: 'server error' }, 500))
    await expect(processText('test')).rejects.toThrow()
  })
})

describe('getGraph', () => {
  it('GETs /api/graph and returns the graph', async () => {
    vi.stubGlobal('fetch', mockFetch(GRAPH))
    const result = await getGraph()
    expect(fetch.mock.calls[0][0]).toBe('/api/graph')
    expect(result).toEqual(GRAPH)
  })
})

describe('deleteNode', () => {
  it('DELETEs /api/nodes/:id', async () => {
    vi.stubGlobal('fetch', mockFetch({ ok: true }))
    await deleteNode('node-123')
    const [url, opts] = fetch.mock.calls[0]
    expect(url).toBe('/api/nodes/node-123')
    expect(opts.method).toBe('DELETE')
  })
})

describe('searchNodes', () => {
  it('GETs /api/search with the encoded query', async () => {
    vi.stubGlobal('fetch', mockFetch([]))
    await searchNodes('ali ce')
    expect(fetch.mock.calls[0][0]).toBe('/api/search?q=ali%20ce')
  })
})
