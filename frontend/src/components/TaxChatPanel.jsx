import { useState } from 'react';
import { askTaxCopilot } from '../api';

export default function TaxChatPanel({ activeRecordId }) {
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: 'Ask me anything about Indian income tax slabs, HRA, Section 80C/80D/NPS, or how to optimize your saved tax profile!',
      sources: [],
    },
  ]);
  const [loading, setLoading] = useState(false);

  const quickPrompts = [
    'Which regime is better for my saved profile and why?',
    'How much unused 80C and NPS headroom do I have?',
    'Explain Section 87A rebate under the New Tax Regime.',
  ];

  const sendQuestion = async (textToSend) => {
    const q = textToSend || question;
    if (!q.trim()) return;

    setMessages((prev) => [...prev, { role: 'user', text: q }]);
    setQuestion('');
    setLoading(true);

    try {
      const res = await askTaxCopilot(q, activeRecordId);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: res.data.answer,
          sources: res.data.sources_used || [],
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: 'Error reaching AI Co-Pilot: ' + (err.response?.data?.detail || err.message),
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card shadow-sm border-0 h-100">
      <div className="card-header bg-primary text-white d-flex justify-content-between align-items-center">
        <span className="fw-semibold">AI Tax Co-Pilot (RAG + MySQL Context)</span>
        <span className="badge bg-light text-primary">
          {activeRecordId ? `Linked: Record #${activeRecordId}` : 'General Mode'}
        </span>
      </div>

      <div className="card-body d-flex flex-column" style={{ height: '540px' }}>
        <div className="mb-2 d-flex flex-wrap gap-1">
          {quickPrompts.map((qp, idx) => (
            <button
              key={idx}
              type="button"
              className="btn btn-outline-secondary btn-sm py-0 px-2"
              style={{ fontSize: '0.75rem' }}
              onClick={() => sendQuestion(qp)}
              disabled={loading}
            >
              {qp}
            </button>
          ))}
        </div>

        <div className="flex-grow-1 overflow-auto border rounded p-3 bg-light mb-3">
          {messages.map((msg, i) => (
            <div
              key={i}
              className={`mb-3 p-2 rounded ${
                msg.role === 'user'
                  ? 'bg-primary text-white ms-auto'
                  : 'bg-white border'
              }`}
              style={{ maxWidth: '90%', whiteSpace: 'pre-wrap', fontSize: '0.9rem' }}
            >
              <div>{msg.text}</div>
              {msg.sources && msg.sources.length > 0 && (
                <div className="mt-2 pt-1 border-top text-muted" style={{ fontSize: '0.75rem' }}>
                  <strong>Sources:</strong> {msg.sources.join(' • ')}
                </div>
              )}
            </div>
          ))}
          {loading && <div className="text-muted small">Retrieving tax rules & analyzing...</div>}
        </div>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            sendQuestion();
          }}
          className="input-group"
        >
          <input
            type="text"
            className="form-control"
            placeholder="Ask a tax question..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={loading}
          />
          <button className="btn btn-primary" type="submit" disabled={loading}>
            Ask
          </button>
        </form>
      </div>
    </div>
  );
}