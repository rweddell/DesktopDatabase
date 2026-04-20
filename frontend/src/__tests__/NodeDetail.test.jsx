import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import NodeDetail from '../components/NodeDetail'

const ALICE = {
  id: 'abc-123',
  label: 'Alice',
  type: 'PERSON',
  created_at: '2026-04-19T10:00:00.000Z',
}

describe('NodeDetail', () => {
  it('renders null when no node is provided', () => {
    const { container } = render(
      <NodeDetail node={null} onDelete={vi.fn()} onClose={vi.fn()} />
    )
    expect(container.firstChild).toBeNull()
  })

  it('displays the node label and type', () => {
    render(<NodeDetail node={ALICE} onDelete={vi.fn()} onClose={vi.fn()} />)
    expect(screen.getByText('Alice')).toBeInTheDocument()
    expect(screen.getByText('PERSON')).toBeInTheDocument()
  })

  it('calls onDelete with the node id when remove is clicked', () => {
    const onDelete = vi.fn()
    render(<NodeDetail node={ALICE} onDelete={onDelete} onClose={vi.fn()} />)
    fireEvent.click(screen.getByRole('button', { name: /remove/i }))
    expect(onDelete).toHaveBeenCalledWith('abc-123')
  })

  it('calls onClose when the × button is clicked', () => {
    const onClose = vi.fn()
    render(<NodeDetail node={ALICE} onDelete={vi.fn()} onClose={onClose} />)
    fireEvent.click(screen.getByRole('button', { name: /close/i }))
    expect(onClose).toHaveBeenCalled()
  })
})
