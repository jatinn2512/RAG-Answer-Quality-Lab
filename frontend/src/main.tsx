import { useRef, useState, type FormEvent } from 'react'
import { createRoot } from 'react-dom/client'
import './style.css'

const suggestedQuestions = [
  'What is Redis and why is it used in backend applications?',
  'How does the cache-aside pattern work?',
  'How does JWT authentication work?',
  'How do PostgreSQL indexes improve query performance?',
  'What should a Node.js writable stream do when write() returns false?',
]

type Passage = {
  chunk_id: string
  document_id: string
  title: string
  section: string
  path: string
  text: string
  score: number
}
type Claim = { text: string; chunk_id: string; quote: string }
type Answer = {
  status: 'answered' | 'insufficient_context'
  answer: string
  claims: Claim[]
  chunks: Passage[]
}

function Response({ result }: { result: Answer }) {
  const cited = [...new Set(result.claims.map(claim => claim.chunk_id))]
  const sources = cited.map(id => result.chunks.find(chunk => chunk.chunk_id === id)!)
  return <section className="response" aria-labelledby="answer-heading">
    <h2 id="answer-heading">Answer</h2>
    {result.status === 'insufficient_context'
      ? <p className="abstention">{result.answer}</p>
      : <p className="answer-text">{result.claims.map((claim, i) => {
        const number = cited.indexOf(claim.chunk_id) + 1
        return <span key={i}>{claim.text} <a className="citation" href={`#source-${number}`}
          aria-label={`Source ${number}`}>[{number}]</a>{' '}</span>
      })}</p>}
    {sources.length > 0 && <div className="sources"><h3>Sources</h3>
      <ol>{sources.map((chunk, i) => <li key={chunk.chunk_id} id={`source-${i + 1}`}>
        <strong>{chunk.title}</strong><span className="metadata">{chunk.section} · {chunk.chunk_id}</span>
        {result.claims.filter(claim => claim.chunk_id === chunk.chunk_id).map((claim, j) =>
          <blockquote key={j}>{claim.quote}</blockquote>)}
      </li>)}</ol>
    </div>}
    <details className="context" open={result.status === 'insufficient_context'}>
      <summary>Retrieved context <span>{result.chunks.length} passages</span></summary>
      {result.chunks.map(chunk => <article key={chunk.chunk_id}>
        <h3>{chunk.title}</h3><p className="metadata">{chunk.section} · cosine {chunk.score.toFixed(3)}</p>
        <p>{chunk.text}</p><small>{chunk.path} · {chunk.chunk_id}</small>
      </article>)}
    </details>
  </section>
}

function App() {
  const questionInput = useRef<HTMLTextAreaElement>(null)
  const [question, setQuestion] = useState('')
  const [result, setResult] = useState<Answer | null>(null)
  const [asked, setAsked] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function ask(event: FormEvent) {
    event.preventDefault()
    const submitted = question.trim()
    if (!submitted || busy) return
    setBusy(true)
    setError('')
    setResult(null)
    setAsked(submitted)
    try {
      const response = await fetch('/api/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: submitted }),
      })
      const data = await response.json().catch(() => null)
      if (!response.ok || !data) {
        throw new Error(typeof data?.detail === 'string' ? data.detail :
          'Could not get an answer. Check that the local FastAPI server is running.')
      }
      setResult(data as Answer)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'The request failed. Try again.')
    } finally {
      setBusy(false)
    }
  }
  return <main>
    <header>
      <h1>RAG Answer Quality Lab</h1>
      <p>Ask a backend engineering question and inspect the passages behind the answer.</p>
    </header>
    <form onSubmit={ask}>
      <label htmlFor="question">Your question</label>
      <textarea ref={questionInput} id="question" rows={3} maxLength={2000} value={question} disabled={busy}
        onChange={event => setQuestion(event.target.value)} required />
      <section className="suggestions" aria-labelledby="suggestions-heading">
        <h2 id="suggestions-heading">Try asking</h2>
        <div className="suggestion-chips">
          {suggestedQuestions.map(suggestion => (
            <button key={suggestion} type="button" disabled={busy} onClick={() => {
              setQuestion(suggestion)
              questionInput.current?.focus()
            }}>{suggestion}</button>
          ))}
        </div>
      </section>
      <div className="form-actions">
        <button disabled={busy || !question.trim()} type="submit">{busy ? 'Asking…' : 'Ask'}</button>
      </div>
    </form>
    {busy && <p role="status" className="notice">Retrieving passages and preparing an answer…</p>}
    {error && <p role="alert" className="error">{error}</p>}
    {result && <div aria-live="polite"><p className="asked">{asked}</p><Response result={result} /></div>}
  </main>
}

createRoot(document.getElementById('root')!).render(<App />)
