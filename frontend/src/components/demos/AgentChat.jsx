import { useState, useRef, useEffect } from "react";
import { api, MODELS } from "@/lib/api";
import { toast } from "sonner";

const SUGGESTIONS = [
  "Brief me on EPIC™ and how it differs from generic agentic AI.",
  "What is sovereign-by-design, and why does it matter to NSW Government?",
  "Outline a pilot deployment plan for Hunter New England LHD.",
  "How does S.A.G.E enforce audit-by-default at the schema level?",
];

const sessionKey = () => {
  let s = localStorage.getItem("bbm_session");
  if (!s) {
    s = "bbm-" + Math.random().toString(36).slice(2, 10) + "-" + Date.now();
    localStorage.setItem("bbm_session", s);
  }
  return s;
};

const AgentChat = () => {
  const [picked, setPicked] = useState(MODELS[0]);
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => sessionKey());
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, loading]);

  const send = async (text) => {
    const msg = (text ?? input).trim();
    if (!msg || loading) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", content: msg, ts: Date.now() }]);
    setLoading(true);
    try {
      const res = await api.post("/chat", {
        session_id: sessionId,
        provider: picked.provider,
        model: picked.model,
        message: msg,
      });
      setMessages((m) => [...m, {
        role: "agent",
        content: res.data.reply,
        provider: res.data.provider,
        model: res.data.model,
        ts: Date.now(),
      }]);
    } catch (e) {
      const detail = e?.response?.data?.detail || e.message || "Unknown failure";
      const friendly = detail.includes("Budget has been exceeded")
        ? "Universal key budget exceeded for this provider. Try another model — Claude Sonnet 4.6 or GPT-5 are open."
        : detail;
      toast.error("Sovereign agent unreachable", { description: friendly });
      setMessages((m) => [...m, {
        role: "agent",
        content: `// [ERROR] ${friendly}`,
        provider: picked.provider,
        model: picked.model,
        error: true,
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div data-testid="demo-agent-chat" className="border border-bbm-border bg-bbm-bg">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between border-b border-bbm-border px-5 py-3 gap-3">
        <div className="flex items-center gap-3">
          <span className="inline-block w-2 h-2 rounded-full bg-bbm-accent bbm-pulse" />
          <span className="font-mono text-[11px] tracking-meta text-bbm-text">SOVEREIGN AGENT · MULTI-MODEL</span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {MODELS.map((m) => (
            <button
              key={m.provider + m.model}
              data-testid={`model-${m.provider}-${m.model}`}
              onClick={() => setPicked(m)}
              className={`font-mono text-[10px] tracking-meta px-3 py-1.5 border transition-colors ${
                picked.model === m.model && picked.provider === m.provider
                  ? "border-bbm-accent text-bbm-accent bg-bbm-accent/5"
                  : "border-bbm-border text-bbm-sub hover:text-bbm-text hover:border-bbm-borderHi"
              }`}
            >
              {m.label}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 min-h-[520px]">
        <div className="lg:col-span-3 border-r border-bbm-border p-5 bbm-scanline">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">
            SESSION · {sessionId.slice(0, 20)}… · ROUTED TO {picked.label}
          </div>
          <div className="space-y-5 max-h-[420px] overflow-auto pr-2 font-mono text-[12.5px] leading-relaxed">
            {messages.length === 0 && (
              <div className="text-bbm-sub">
                <div>// BBMEDS Sovereign Agent ready.</div>
                <div>// Ask about EPIC™, S.A.G.E™, governance-by-design, or pilot pathways.</div>
              </div>
            )}
            {messages.map((m, i) => (
              <div key={i} className="space-y-1">
                <div className={`text-[10px] tracking-meta ${m.role === "user" ? "text-bbm-brass" : "text-bbm-accent"}`}>
                  {m.role === "user"
                    ? "[OPERATOR]"
                    : `[AGENT · ${(m.provider || picked.provider).toUpperCase()} · ${(m.model || picked.model).toUpperCase()}]`}
                </div>
                <div className={`whitespace-pre-wrap ${m.error ? "text-red-400" : "text-bbm-text"}`}>{m.content}</div>
              </div>
            ))}
            {loading && (
              <div className="space-y-1">
                <div className="text-[10px] tracking-meta text-bbm-accent">
                  [AGENT · {picked.provider.toUpperCase()} · {picked.model.toUpperCase()}]
                </div>
                <div className="text-bbm-sub">
                  <span className="inline-block w-2 h-3 bg-bbm-accent animate-pulse mr-2 align-middle" />
                  Composing sovereign response…
                </div>
              </div>
            )}
            <div ref={endRef} />
          </div>

          <div className="mt-5 border-t border-bbm-border pt-4 flex items-end gap-2">
            <textarea
              data-testid="agent-chat-input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  send();
                }
              }}
              rows={2}
              placeholder="Compose directive…"
              className="flex-1 bg-transparent border border-bbm-border focus:border-bbm-accent outline-none font-mono text-[12.5px] text-bbm-text p-3 resize-none"
            />
            <button
              data-testid="agent-chat-send"
              onClick={() => send()}
              disabled={loading || !input.trim()}
              className="font-mono text-[11px] tracking-meta px-4 h-12 border border-bbm-accent text-bbm-accent hover:bg-bbm-accent hover:text-black disabled:opacity-40 transition-colors"
            >
              {loading ? "TRANSMIT…" : "TRANSMIT ▸"}
            </button>
          </div>
        </div>

        <div className="lg:col-span-1 p-5 bg-bbm-surface">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">SUGGESTED DIRECTIVES</div>
          <div className="space-y-2">
            {SUGGESTIONS.map((s, i) => (
              <button
                key={i}
                onClick={() => send(s)}
                className="text-left w-full px-3 py-2 border border-bbm-border hover:border-bbm-accent hover:text-bbm-accent text-bbm-text font-sans text-[12.5px] leading-snug transition-colors"
              >
                {s}
              </button>
            ))}
          </div>
          <div className="bbm-rule my-6" />
          <div className="font-mono text-[10px] tracking-meta text-bbm-sub leading-relaxed">
            Connect any of the major frontier models above, or wire in your own
            agent. All sessions are logged to the sovereign audit ledger.
          </div>
        </div>
      </div>
    </div>
  );
};

export default AgentChat;
