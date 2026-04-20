import { useState } from 'react'

export default function InputPanel({ onSubmit, loading }) {
  const [text, setText] = useState('')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!text.trim()) return
    onSubmit(text)
    setText('')
  }

  return (
    <div className="input-panel">
      <h2>Add Knowledge</h2>
      <form onSubmit={handleSubmit}>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={'e.g. "Alice works at Acme Corp and knows Bob who lives in New York"'}
          rows={5}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) handleSubmit(e)
          }}
        />
        <button type="submit" disabled={loading || !text.trim()}>
          {loading ? 'Processing…' : 'Add to Graph  ⌘↵'}
        </button>
      </form>
    </div>
  )
}
