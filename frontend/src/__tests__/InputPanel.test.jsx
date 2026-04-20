import { render, screen, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import InputPanel from '../components/InputPanel'

describe('InputPanel', () => {
  it('renders the textarea and submit button', () => {
    render(<InputPanel onSubmit={vi.fn()} loading={false} />)
    expect(screen.getByRole('textbox')).toBeInTheDocument()
    expect(screen.getByRole('button')).toBeInTheDocument()
  })

  it('calls onSubmit with the typed text and clears the field', async () => {
    const onSubmit = vi.fn()
    render(<InputPanel onSubmit={onSubmit} loading={false} />)

    const textarea = screen.getByRole('textbox')
    await userEvent.type(textarea, 'Alice works at Acme')
    fireEvent.click(screen.getByRole('button'))

    expect(onSubmit).toHaveBeenCalledWith('Alice works at Acme')
    expect(textarea.value).toBe('')
  })

  it('disables the button while loading', () => {
    render(<InputPanel onSubmit={vi.fn()} loading={true} />)
    expect(screen.getByRole('button')).toBeDisabled()
  })

  it('disables the button when textarea is empty', () => {
    render(<InputPanel onSubmit={vi.fn()} loading={false} />)
    expect(screen.getByRole('button')).toBeDisabled()
  })

  it('does not call onSubmit when text is only whitespace', async () => {
    const onSubmit = vi.fn()
    render(<InputPanel onSubmit={onSubmit} loading={false} />)
    await userEvent.type(screen.getByRole('textbox'), '   ')
    fireEvent.click(screen.getByRole('button'))
    expect(onSubmit).not.toHaveBeenCalled()
  })

  it('submits on Ctrl+Enter', async () => {
    const onSubmit = vi.fn()
    render(<InputPanel onSubmit={onSubmit} loading={false} />)
    const textarea = screen.getByRole('textbox')
    await userEvent.type(textarea, 'some text')
    fireEvent.keyDown(textarea, { key: 'Enter', ctrlKey: true })
    expect(onSubmit).toHaveBeenCalledWith('some text')
  })
})
