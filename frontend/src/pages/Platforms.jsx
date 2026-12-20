import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import SectionHeader from "@/components/ui-custom/SectionHeader";
import ASSETS from "@/lib/assets";
import { Link } from "react-router-dom";

const FALLBACK = [
  { code: "EPIC", name: "EPIC\u2122", tagline: "Ethical Predictive Intelligence Core", summary: "Interpretable, auditable, policy-aligned decision intelligence." },
  { code: "SAGE", name: "S.A.G.E\u2122", tagline: "Sovereign Autonomous Governance Engine", summary: "Policy lifecycle, compliance and audit operations as native primitives." },
  { code: "EPICOS", name: "EPIC.OS\u2122", tagline: "AI-Native Multi-Agent Operating System", summary: "Runtime orchestration, agent registration, inter-agent protocol (EAMP)." },
  { code: "WORLDVIEW", name: "WORLDVIEW\u2122", tagline: "National Situational Awareness", summary: "Real-time geospatial intelligence, compliance, and decision support." },
  { code: "FLOWGRAPH", name: "National Flow Graph", tagline: "Infrastructure Modelling", summary: "Network topology, scenario simulation, predictive resilience." },
  { code: "UNISYS", name: "UNI-SYSTEM\u2122", tagline: "Sovereign Robotics Architecture", summary: "Unified hardware/software stack." },
  { code: "UNIBALL", name: "UNI-BALL\u2122", tagline: "Autonomous Field Unit", summary: "Mobile, sensor-rich field robotics." },
  { code: "UNIBOB", name: "UNI-BOB\u2122", tagline: "Embedded Cognitive Engine", summary: "Operator-safe reasoning for UNI-BALL." },
  { code: "W2M", name: "Walk-2-Map\u2122", tagline: "Field-Layer Digital Twin", summary: "Ground-truth capture feeding WORLDVIEW and the National Flow Graph." },
  { code: "CIVICLENS", name: "CivicLens", tagline: "Policy Transparency Platform", summary: "Structured community engagement and real-time policy visibility." },
  { code: "SPMD", name: "SPMD", tagline: "Predictive Mission Deployment", summary: "Multi-agent mission coordination for emergency, defence, infrastructure." },
];

const SPECS = {
  EPIC: { latency: "p95 < 200ms", throughput: "10,000 RPS", layer: "Reasoning Core" },
  SAGE: { latency: "policy deploy < 5 min", throughput: "compliance check < 500ms", layer: "Governance" },
  EPICOS: { latency: "agent reg < 100ms", throughput: "workflow step < 1s", layer: "Runtime" },
  WORLDVIEW: { latency: "real-time WS", throughput: "national tile cache", layer: "Geospatial" },
  FLOWGRAPH: { latency: "sub-second query", throughput: "millions of nodes", layer: "Graph" },
  UNISYS: { latency: "—", throughput: "—", layer: "Unified Architecture" },
  UNIBALL: { latency: "field-ready", throughput: "multi-sensor", layer: "Hardware" },
  UNIBOB: { latency: "operator-safe", throughput: "embedded", layer: "Cognitive" },
  W2M: { latency: "field capture", throughput: "digital twin", layer: "Field" },
  CIVICLENS: { latency: "—", throughput: "SaaS", layer: "Civic" },
  SPMD: { latency: "mission grade", throughput: "multi-agent", layer: "Mission" },
};

const Platforms = () => {
  const [list, setList] = useState(FALLBACK);

  useEffect(() => {
    api.get("/platforms").then((res) => {
      if (res.data?.platforms?.length) setList(res.data.platforms);
    }).catch(() => {});
  }, []);

  return (
    <div data-testid="page-platforms">
      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 pt-20 pb-12">
        <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">
          FILE · 03 / THE INSTRUMENTS
        </div>
        <h1 className="font-serif text-5xl md:text-7xl lg:text-[88px] leading-[0.95] text-bbm-text max-w-5xl">
          Eleven instruments.<br />
          <span className="italic text-bbm-brass">One sovereign stack.</span>
        </h1>
        <p className="mt-6 font-sans text-base md:text-lg text-bbm-sub max-w-2xl leading-relaxed">
          The BBMEDS ecosystem is architected as a unified sovereign stack — not a collection of point
          solutions. Each instrument has a defined seat in the doctrine, a defined data contract with
          its neighbours, and a defined compliance posture from day one.
        </p>
      </section>

      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 pb-28">
        <div className="grid grid-cols-12 gap-px bg-bbm-border border border-bbm-border">
          {list.map((p, idx) => {
            const spec = SPECS[p.code] || { latency: "—", throughput: "—", layer: "—" };
            const span = idx < 4 ? "lg:col-span-6" : "lg:col-span-4";
            return (
              <div
                key={p.code}
                data-testid={`platform-card-${p.code}`}
                className={`col-span-12 ${span} bg-bbm-bg p-8 lg:p-10 min-h-[280px] flex flex-col justify-between hover:bg-bbm-surface transition-colors`}
              >
                <div>
                  <div className="font-mono text-[10px] tracking-meta text-bbm-brass">{p.code} · {spec.layer.toUpperCase()}</div>
                  <h3 className="font-serif text-3xl md:text-4xl text-bbm-text mt-3 leading-tight">{p.name}</h3>
                  <div className="font-sans italic text-bbm-brass mt-2">{p.tagline}</div>
                  <p className="font-sans text-sm text-bbm-sub mt-5 max-w-lg leading-relaxed">{p.summary}</p>
                </div>
                <div className="mt-8 grid grid-cols-3 gap-px bg-bbm-border">
                  <div className="bg-bbm-bg p-3">
                    <div className="font-mono text-[9px] tracking-meta text-bbm-sub">LATENCY</div>
                    <div className="font-mono text-xs text-bbm-text mt-1">{spec.latency}</div>
                  </div>
                  <div className="bg-bbm-bg p-3">
                    <div className="font-mono text-[9px] tracking-meta text-bbm-sub">THROUGHPUT</div>
                    <div className="font-mono text-xs text-bbm-text mt-1">{spec.throughput}</div>
                  </div>
                  <div className="bg-bbm-bg p-3">
                    <div className="font-mono text-[9px] tracking-meta text-bbm-sub">LAYER</div>
                    <div className="font-mono text-xs text-bbm-accent mt-1">{spec.layer}</div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      <section className="border-y border-bbm-border bg-bbm-surface">
        <div className="max-w-[1440px] mx-auto px-6 lg:px-10 py-20 grid grid-cols-12 gap-10">
          <div className="col-span-12 lg:col-span-6">
            <SectionHeader
              chapter="—"
              eyebrow="ARCHITECTURE POSTURE"
              title={<>Compliance is a <span className="italic text-bbm-brass">primitive,</span> not a feature.</>}
            />
            <p className="font-sans text-bbm-text leading-relaxed mt-6">
              IRAP-aligned design, ASD Essential Eight posture, Australian data residency,
              cryptographically sealed audit chains, and policy lifecycle management exist as
              native primitives — not bolt-on add-ons.
            </p>
            <ul className="mt-8 space-y-3 font-mono text-xs text-bbm-text">
              {[
                "TLS 1.3 in transit · AES-256 at rest · column-level encryption",
                "Immutable audit ledger with cryptographic chain verification",
                "JWT + RBAC enforced at every backend boundary",
                "Australian-hosted, sovereign cloud-ready, multi-tenant",
                "Designed for 10–15 year operational durability",
              ].map((x) => (
                <li key={x} className="flex items-start gap-3">
                  <span className="text-bbm-accent">▸</span>
                  <span>{x}</span>
                </li>
              ))}
            </ul>
          </div>
          <div className="col-span-12 lg:col-span-6">
            <div
              className="w-full aspect-[4/3] bg-cover bg-center border border-bbm-border"
              style={{ backgroundImage: `url(${ASSETS.sage})` }}
            />
            <div className="mt-3 font-mono text-[10px] tracking-meta text-bbm-sub">
              FIG. 02 · S.A.G.E ENGINE · MECHANICAL GOVERNANCE
            </div>
          </div>
        </div>
      </section>

      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 py-28 flex flex-col md:flex-row md:items-end md:justify-between gap-8">
        <div>
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">NEXT FILE</div>
          <h3 className="font-serif text-4xl md:text-5xl text-bbm-text">See the system <span className="italic text-bbm-brass">in motion.</span></h3>
        </div>
        <Link
          to="/demos"
          className="inline-flex items-center gap-3 px-6 h-12 border border-bbm-accent text-bbm-accent font-mono text-[11px] tracking-meta hover:bg-bbm-accent hover:text-black transition-colors"
        >
          Enter live demos ▸
        </Link>
      </section>
    </div>
  );
};

export default Platforms;
