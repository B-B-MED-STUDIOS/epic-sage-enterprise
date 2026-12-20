import { useState } from "react";
import EpicConsole from "@/components/demos/EpicConsole";
import Worldview from "@/components/demos/Worldview";
import AuditLog from "@/components/demos/AuditLog";
import AgentChat from "@/components/demos/AgentChat";

const TABS = [
  { id: "epic", label: "EPIC™ CONSOLE", sub: "Operational intelligence" },
  { id: "worldview", label: "WORLDVIEW™", sub: "National situational awareness" },
  { id: "sage", label: "S.A.G.E™ LEDGER", sub: "Governance & audit chain" },
  { id: "agent", label: "SOVEREIGN AGENT", sub: "Multi-model LLM chat" },
];

const Demos = () => {
  const [tab, setTab] = useState("epic");

  return (
    <div data-testid="page-demos">
      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 pt-20 pb-10">
        <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">
          FILE · 04 / SIMULATED CONSOLES
        </div>
        <h1 className="font-serif text-5xl md:text-7xl lg:text-[88px] leading-[0.95] text-bbm-text max-w-5xl">
          The dossier is interactive.<br />
          <span className="italic text-bbm-brass">Open any instrument.</span>
        </h1>
        <p className="mt-6 font-sans text-base md:text-lg text-bbm-sub max-w-2xl leading-relaxed">
          These consoles poll the studio's backend on a sovereign cadence — the telemetry they
          show is simulated demo data, not live operational data. The Sovereign Agent demo routes
          to frontier models — including GPT-5, Claude Sonnet 4.6, and Gemini 3.1 Pro — through a
          sovereign routing layer when a model key is configured.
        </p>
      </section>

      <section className="max-w-[1440px] mx-auto px-6 lg:px-10">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-px bg-bbm-border border border-bbm-border">
          {TABS.map((t) => (
            <button
              key={t.id}
              data-testid={`demo-tab-${t.id}`}
              onClick={() => setTab(t.id)}
              className={`p-5 text-left bg-bbm-bg hover:bg-bbm-surface transition-colors ${
                tab === t.id ? "ring-1 ring-inset ring-bbm-accent" : ""
              }`}
            >
              <div className={`font-mono text-[11px] tracking-meta ${tab === t.id ? "text-bbm-accent" : "text-bbm-text"}`}>
                {t.label}
              </div>
              <div className="font-sans text-xs text-bbm-sub mt-2">{t.sub}</div>
            </button>
          ))}
        </div>
      </section>

      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 mt-8 pb-28">
        {tab === "epic" && <EpicConsole />}
        {tab === "worldview" && <Worldview />}
        {tab === "sage" && <AuditLog />}
        {tab === "agent" && <AgentChat />}
      </section>
    </div>
  );
};

export default Demos;
