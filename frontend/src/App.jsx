import React, { useState } from 'react';

export default function App() {
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hello! Tell me a bit about yourself (your state, occupation, or income) so I can find the best government schemes for you.' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = input;
    setMessages((prev) => [...prev, { role: 'user', text: userMessage }]);
    setInput('');
    setLoading(true);

    const historyString = messages.map(m => `${m.role}: ${m.text}`).join('\n');

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage, history: historyString }),
      });
      const data = await response.json();
      setMessages((prev) => [...prev, { role: 'assistant', text: data.response }]);
    } catch (error) {
      setMessages((prev) => [...prev, { role: 'assistant', text: 'Error communicating with the recommendation engine.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-screen bg-slate-900 text-slate-100 font-sans">
      <div className="flex flex-col flex-1 max-w-4xl mx-auto p-6">
        <header className="pb-4 border-b border-slate-700">
          <h1 className="text-2xl font-bold text-blue-400">Scheme AI Assistant</h1>
          <p className="text-xs text-slate-400">Agentic RAG Recommendation System</p>
        </header>

        <div className="flex-1 overflow-y-auto my-4 space-y-4 pr-2">
          {messages.map((msg, index) => (
            <div key={index} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-xl p-4 rounded-xl shadow-md whitespace-pre-wrap ${
                msg.role === 'user' ? 'bg-blue-600 text-white' : 'bg-slate-800 text-slate-200 border border-slate-700'
              }`}>
                {msg.text}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start">
              <div className="bg-slate-800 border border-slate-700 p-4 rounded-xl text-slate-400 animate-pulse">
                Agent is reviewing eligibility criteria...
              </div>
            </div>
          )}
        </div>

        <form onSubmit={handleSend} className="flex gap-2">
          <input
            type="text"
            className="flex-1 bg-slate-800 border border-slate-700 rounded-xl px-4 py-3 text-slate-200 focus:outline-none focus:border-blue-500"
            placeholder="Ask about schemes (e.g., 'I am a student from Tamil Nadu...')"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={loading}
          />
          <button
            type="submit"
            className="bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 text-white px-6 py-3 rounded-xl font-medium transition-colors"
            disabled={loading}
          >
            Send
          </button>
        </form>
      </div>
    </div>
  );
}