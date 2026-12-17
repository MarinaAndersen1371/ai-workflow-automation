import ReactMarkdown from 'react-markdown'
import remarkMath from 'remark-math'
import rehypeKatex from 'rehype-katex'

import { sendMessage } from './services/api'
import { useEffect, useRef, useState } from 'react'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

function App() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: 'smooth',
    })
  }, [messages, loading])

  async function handleSend() {
    const message = input.trim()

    if (!message || loading) return

    setInput('')
    setError('')

    setMessages((previous) => [
      ...previous,
      { role: 'user', content: message },
    ])

    setLoading(true)

    try {
      const response = await sendMessage(message)

      setMessages((previous) => [
        ...previous,
        { role: 'assistant', content: response.response },
      ])
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Something went wrong',
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen bg-slate-950 text-white flex flex-col">
      <header className="flex items-center justify-between border-b border-slate-800 p-5">
        <div>
          <h1 className="text-2xl font-bold">
            AI Workflow Automation
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Your intelligent tool-calling assistant
          </p>
        </div>

        <button
          onClick={() => {
            setMessages([])
            setError('')
          }}
          disabled={loading || messages.length === 0}
          className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-40"
        >
          New chat
        </button>
      </header>

      <section className="flex-1 w-full max-w-4xl mx-auto px-4 py-8 space-y-6">
       
        {messages.length === 0 && (
          <div className="mx-auto mt-10 max-w-2xl">
            <div className="mb-8 text-center">
              <h2 className="text-3xl font-semibold">
                AI Workflow Assistant
              </h2>
              <p className="mt-3 text-slate-400">
                Try asking me to perform one of these tasks:
              </p>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-xl border border-slate-700 bg-slate-800/60 p-5">
                <h3 className="font-semibold text-blue-400">
                  Calculator
                </h3>
                <p className="mt-2 text-sm text-slate-300">
                  Perform arithmetic calculations.
                </p>
                <p className="mt-3 text-sm italic text-slate-400">
                  Example: "Calculate (25 + 15) * 2"
                </p>
              </div>

              <div className="rounded-xl border border-slate-700 bg-slate-800/60 p-5">
                <h3 className="font-semibold text-blue-400">
                  Text Statistics
                </h3>
                <p className="mt-2 text-sm text-slate-300">
                  Count words, characters, and sentences.
                </p>
                <p className="mt-3 text-sm italic text-slate-400">
                  Example: "Count the words, characters, and sentences in this text: AI automation makes workflows faster."
                </p>
              </div>

              <div className="rounded-xl border border-slate-700 bg-slate-800/60 p-5 sm:col-span-2">
                <h3 className="font-semibold text-blue-400">
                  Weather (simulated)
                </h3>
                <p className="mt-2 text-sm text-slate-300">
                  Get current weather conditions and a three-day forecast for a city.
                </p>
                <p className="mt-3 text-sm italic text-slate-400">
                  Example: "What's the current weather and three-day forecast for Madrid?"
                </p>
              </div>
            </div>

            <p className="mt-6 text-center text-xs text-slate-500">
              This is a tool-calling demonstration, not a general-purpose
              assistant. Other questions may receive a general AI response,
              but specialized tools are available only for the tasks above.
            </p>
          </div>
        )}


        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${
              message.role === 'user'
                ? 'justify-end'
                : 'justify-start'
            }`}
          >
            <div
              className={`max-w-[85%] rounded-2xl px-5 py-4 shadow-sm ${
                message.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-800 text-slate-100 border border-slate-700'
              }`}
            >
              {message.role === 'assistant' ? (
                <div className="break-words">
                  <ReactMarkdown
                    remarkPlugins={[remarkMath]}
                    rehypePlugins={[rehypeKatex]}
                  >
                    {message.content}
                  </ReactMarkdown>
                </div>
              ) : (
                <p className="whitespace-pre-wrap break-words">
                  {message.content}
                </p>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="flex items-center gap-3 rounded-2xl bg-slate-800 px-5 py-3">
              <div className="flex gap-1">
                <span className="h-2 w-2 animate-bounce rounded-full bg-blue-400" />
                <span className="h-2 w-2 animate-bounce rounded-full bg-blue-400 [animation-delay:150ms]" />
                <span className="h-2 w-2 animate-bounce rounded-full bg-blue-400 [animation-delay:300ms]" />
              </div>
              <span className="text-sm text-slate-400">
                AI is thinking...
              </span>
            </div>
          </div>
        )}

        {error && (
          <div className="rounded-lg bg-red-950 p-3 text-red-300">
            {error}
          </div>
        )}
      <div ref={messagesEndRef} />
      </section>

      <footer className="sticky bottom-0 border-t border-slate-800 bg-slate-950/95 p-5 backdrop-blur">
        <div className="mx-auto flex max-w-3xl gap-3">
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault()
                void handleSend()
              }
            }}
            placeholder="Ask your AI assistant..."
            disabled={loading}
            className="min-w-0 flex-1 rounded-xl border border-slate-700 bg-slate-900 px-4 py-3 text-white outline-none focus:border-blue-500"
          />

          <button
            onClick={() => void handleSend()}
            disabled={loading || !input.trim()}
            className="min-w-0 flex-1 rounded-xl border border-slate-700 bg-slate-900 px-5 py-4 text-white placeholder:text-slate-500 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 disabled:opacity-50"
          >
            Send
          </button>
        </div>
      </footer>
    </main>
  )
}

export default App
