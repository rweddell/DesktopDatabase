import { useRef, useCallback, useMemo, useState, useEffect } from 'react'
import ForceGraph2D from 'react-force-graph-2d'

const TYPE_COLORS = {
  PERSON: '#58a6ff',
  ORG: '#f78166',
  GPE: '#56d364',
  LOC: '#56d364',
  PRODUCT: '#d2a8ff',
  EVENT: '#ffa657',
  FAC: '#79c0ff',
  WORK_OF_ART: '#ffb3c1',
  CONCEPT: '#8b949e',
}

export default function GraphView({ graphData, onNodeClick, selectedNode }) {
  const containerRef = useRef()
  const [dims, setDims] = useState({ width: 800, height: 600 })

  useEffect(() => {
    if (!containerRef.current) return
    const observer = new ResizeObserver(([entry]) => {
      const { width, height } = entry.contentRect
      setDims({ width, height })
    })
    observer.observe(containerRef.current)
    return () => observer.disconnect()
  }, [])

  const data = useMemo(() => ({
    nodes: graphData.nodes.map((n) => ({ ...n })),
    links: graphData.edges.map((e) => ({ ...e })),
  }), [graphData])

  const nodeCanvasObject = useCallback((node, ctx, globalScale) => {
    const color = TYPE_COLORS[node.type] || TYPE_COLORS.CONCEPT
    const isSelected = selectedNode?.id === node.id
    const r = isSelected ? 8 : 6

    ctx.beginPath()
    ctx.arc(node.x, node.y, r, 0, 2 * Math.PI)
    ctx.fillStyle = color
    ctx.fill()

    if (isSelected) {
      ctx.strokeStyle = '#ffffff'
      ctx.lineWidth = 2 / globalScale
      ctx.stroke()
    }

    const fontSize = Math.max(10, 13 / globalScale)
    ctx.font = `${fontSize}px -apple-system, sans-serif`
    ctx.fillStyle = '#e1e4e8'
    ctx.textAlign = 'center'
    ctx.fillText(node.label, node.x, node.y + r + fontSize * 0.9)
  }, [selectedNode])

  return (
    <div ref={containerRef} style={{ width: '100%', height: '100%' }}>
      <ForceGraph2D
        width={dims.width}
        height={dims.height}
        graphData={data}
        nodeCanvasObject={nodeCanvasObject}
        nodeCanvasObjectMode={() => 'replace'}
        nodePointerAreaPaint={(node, color, ctx) => {
          ctx.beginPath()
          ctx.arc(node.x, node.y, 10, 0, 2 * Math.PI)
          ctx.fillStyle = color
          ctx.fill()
        }}
        linkLabel={(link) => link.label}
        linkColor={() => '#484f58'}
        linkWidth={1.5}
        linkDirectionalArrowLength={5}
        linkDirectionalArrowRelPos={1}
        onNodeClick={onNodeClick}
        backgroundColor="#0f1117"
        cooldownTicks={100}
      />
    </div>
  )
}
