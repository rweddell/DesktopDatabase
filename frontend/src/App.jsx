import { useState, useEffect, useCallback } from 'react'
import InputPanel from './components/InputPanel'
import GraphView from './components/GraphView'
import NodeDetail from './components/NodeDetail'
import { processText, getGraph, deleteNode } from './api'
import './App.css'

const EMPTY_GRAPH = { nodes: [], edges: [] }

const LEGEND = [
  ['PERSON', '#58a6ff'],
  ['ORG', '#f78166'],
  ['GPE / LOC', '#56d364'],
  ['PRODUCT', '#d2a8ff'],
  ['CONCEPT', '#8b949e'],
]

export default function App() {
  const [graphData, setGraphData] = useState(EMPTY_GRAPH)
  const [selectedNode, setSelectedNode] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [status, setStatus] = useState(null)

  useEffect(() => {
    getGraph().then(setGraphData).catch(console.error)
  }, [])

  const handleSubmit = useCallback(async (text) => {
    setLoading(true)
    setError(null)
    setStatus(null)
    try {
      const result = await processText(text)
      setGraphData(result.graph)
      const n = result.nodes_added.length
      const e = result.edges_added.length
      setStatus(`+${n} node${n !== 1 ? 's' : ''}, +${e} edge${e !== 1 ? 's' : ''} added`)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [])

  const handleDelete = useCallback(async (id) => {
    try {
      await deleteNode(id)
      setSelectedNode(null)
      const updated = await getGraph()
      setGraphData(updated)
    } catch (err) {
      setError(err.message)
    }
  }, [])

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <h1>DesktopDB</h1>
          <span className="node-count">{graphData.nodes.length} nodes</span>
        </div>

        <InputPanel onSubmit={handleSubmit} loading={loading} />

        {error && <div className="error">{error}</div>}
        {status && !error && <div className="status">{status}</div>}

        <div className="legend">
          <div className="legend-title">Node types</div>
          {LEGEND.map(([type, color]) => (
            <div key={type} className="legend-item">
              <span className="legend-dot" style={{ background: color }} />
              {type}
            </div>
          ))}
        </div>
      </aside>

      <main className="graph-container">
        {graphData.nodes.length === 0 ? (
          <div className="empty-state">
            <p>Your knowledge graph is empty.</p>
            <span className="empty-hint">Type something in the panel to get started.</span>
          </div>
        ) : (
          <GraphView
            graphData={graphData}
            onNodeClick={setSelectedNode}
            selectedNode={selectedNode}
          />
        )}

        {selectedNode && (
          <NodeDetail
            node={selectedNode}
            onDelete={handleDelete}
            onClose={() => setSelectedNode(null)}
          />
        )}
      </main>
    </div>
  )
}
