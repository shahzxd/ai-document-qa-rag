import { useEffect, useState } from "react";

const API = "http://localhost:8000";

export default function App() {
  const [docs, setDocs] = useState([]);
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("");
  const [activeSources, setActiveSources] = useState([]);

  const loadDocs = async () => {
    try {
      const res = await fetch(`${API}/documents`);
      setDocs((await res.json()).documents);
    } catch {
      setStatus("Backend not reachable on :8000");
    }
  };
  useEffect(() => { loadDocs(); }, []);

  const upload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setStatus(`Uploading ${file.name}...`);
    const form = new FormData();
    form.append("file", file);
    const res = await fetch(`${API}/upload`, { method: "POST", body: form });
    setStatus(res.ok ? `Indexed ${file.name}` : "Upload failed");
    loadDocs();
  };

  const ask = async () => {
    if (!question.trim() || busy) return;
    const q = question;
    setQuestion("");
    setBusy(true);
    setMessages((m) => [...m, { role: "user", text: q }]);
    try {
      const res = await fetch(`${API}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q }),
      });
      const data = await res.json();
      setMessages((m) => [...m, { role: "assistant", text: data.answer, sources: data.sources }]);
      setActiveSources(data.sources || []);
    } catch {
      setMessages((m) => [...m, { role: "assistant", text: "Request failed.", sources: [] }]);
    }
    setBusy(false);
  };

  return (
    <div className="layout">
      <aside>
        <h2>Documents</h2>
        <input type="file" accept=".pdf,.txt,.md" onChange={upload} />
        <p className="status">{status}</p>
        <ul>{docs.map((d) => <li key={d}>{d}</li>)}</ul>
      </aside>

      <main>
        <h1>Document Q&A</h1>
        <div className="chat">
          {messages.map((m, i) => (
            <div key={i} className={`msg ${m.role}`}>{m.text}</div>
          ))}
          {busy && <div className="msg assistant">Thinking...</div>}
        </div>
        <div className="composer">
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && ask()}
            placeholder="Ask about your documents"
          />
          <button onClick={ask} disabled={busy}>Ask</button>
        </div>
      </main>

      <aside>
        <h2>Sources</h2>
        {activeSources.length === 0 && <p className="status">Sources for the latest answer appear here.</p>}
        {activeSources.map((s, i) => (
          <div key={i} className="source">
            <strong>[{i + 1}] {s.source}</strong>
            <p>{s.text}</p>
          </div>
        ))}
      </aside>
    </div>
  );
}
