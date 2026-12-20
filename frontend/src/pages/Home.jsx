import { Link } from "react-router-dom";
import ASSETS from "@/lib/assets";
import SectionHeader from "@/components/ui-custom/SectionHeader";

const TENETS = [
  "SOVEREIGN BY DESIGN",
  "AUDIT BY DEFAULT",
  "GOVERNANCE-BY-DESIGN",
  "LONG-HORIZON RESILIENCE",
  "AUSTRALIAN DATA RESIDENCY",
  "DEPLOYMENT-READY · NOT DEMO-READY",
  "INTERPRETABLE INTELLIGENCE",
  "INSTITUTIONAL-SCALE",
];

const Home = () => {
  return (
    <div data-testid="page-home">
      {/* HERO */}
      <section className="relative min-h-[88vh] flex items-end overflow-hidden">
        <div
          className="absolute inset-0"
          style={{
            backgroundImage: `linear-gradient(180deg, rgba(10,9,8,0.55) 0%, rgba(10,9,8,0.95) 100%), url(${ASSETS.hero})`,
            backgroundSize: "cover",
            backgroundPosition: "center",
          }}
        />
        <div className="absolute inset-0 bbm-scanline pointer-events-none opacity-50" />

        <div className="relative max-w-[1440px] mx-auto px-6 lg:px-10 pb-20 pt-32 w-full">
          <div className="grid grid-cols-12 gap-6 items-end">
            <div className="col-span-12 lg:col-span-8">
              <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-6 flex flex-wrap items-center gap-3">
                <span>FILE · 00 / SOVEREIGN INTELLIGENCE</span>
                <span className="inline-block w-6 h-px bg-bbm-brass" />
                <span>ABN 32 328 806 584</span>
                <span className="inline-block w-6 h-px bg-bbm-brass" />
                <span className="text-bbm-accent">SYS.AUTH OK</span>
              </div>
              <h1 className="font-serif text-[44px] sm:text-6xl lg:text-[88px] leading-[0.95] text-bbm-text">
                A sovereign studio for <span className="italic text-bbm-brass">the long</span><br />
                horizon of Australian intelligence.
              </h1>
              <p className="mt-8 font-sans text-base md:text-lg text-bbm-sub max-w-2xl leading-relaxed">
                BUILTBY <span className="italic text-bbm-brass">M.E.D</span> Studios designs deployment-ready
                digital infrastructure, civic technology, and operational intelligence for Australian
                government, defence and critical infrastructure — engineered for institutional scale
                and the multi-decade arc that follows.
              </p>
              <div className="mt-10 flex flex-wrap items-center gap-3">
                <Link
                  to="/demos"
                  data-testid="home-cta-demos"
                  className="inline-flex items-center gap-3 px-6 h-12 border border-bbm-accent text-bbm-accent font-mono text-[11px] tracking-meta hover:bg-bbm-accent hover:text-black transition-colors"
                >
                  <span className="w-1.5 h-1.5 rounded-full bg-bbm-accent bbm-pulse" />
                  Enter the live console ▸
                </Link>
                <Link
                  to="/pilot"
                  data-testid="home-cta-pilot"
                  className="inline-flex items-center gap-3 px-6 h-12 border border-bbm-borderHi text-bbm-text font-mono text-[11px] tracking-meta hover:border-bbm-text transition-colors"
                >
                  Apply as pilot partner
                </Link>
              </div>
            </div>

            <div className="col-span-12 lg:col-span-4">
              <div className="border border-bbm-border bg-bbm-surface/80 backdrop-blur-md p-6">
                <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">DOSSIER ENTRY · 01</div>
                <blockquote className="font-serif italic text-2xl text-bbm-text leading-snug">
                  “I’m not launching a product. I’m not raising capital. I’m building the foundations
                  for a multi-decade ecosystem.”
                </blockquote>
                <div className="font-mono text-[10px] tracking-meta text-bbm-sub mt-5">
                  — M. E. DOWLEY · FOUNDER · HUNTER REGION, NSW
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* TENETS MARQUEE */}
      <section className="border-y border-bbm-border bg-bbm-surface overflow-hidden">
        <div className="relative">
          <div className="flex w-max animate-ticker py-5">
            {[...TENETS, ...TENETS, ...TENETS].map((t, i) => (
              <div key={i} className="flex items-center gap-8 px-8">
                <span className="font-serif italic text-bbm-brass text-xl">⌘</span>
                <span className="font-mono text-[11px] tracking-meta text-bbm-text">{t}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* PLATFORM PREVIEW */}
      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 py-28 lg:py-40">
        <SectionHeader
          chapter="II"
          eyebrow="THE PLATFORM SUITE"
          title={<>A single sovereign stack. <span className="italic text-bbm-brass">Eleven instruments.</span></>}
          lead="From the ethical reasoning core of EPIC™ down to the sensor-rich field robotics of UNI-BALL™, every layer is engineered to be auditable, interoperable, and Australian-hosted."
        />

        <div className="mt-16 grid grid-cols-12 gap-px bg-bbm-border border border-bbm-border">
          {[
            { code: "EPIC™", title: "Ethical Predictive Intelligence Core", body: "Interpretable, auditable, policy-aligned decision intelligence.", span: "lg:col-span-6", h: "min-h-[260px]" },
            { code: "S.A.G.E™", title: "Sovereign Autonomous Governance Engine", body: "Policy lifecycle, compliance & audit as native primitives.", span: "lg:col-span-3", h: "min-h-[260px]" },
            { code: "EPIC.OS™", title: "Multi-Agent Operating System", body: "Runtime orchestration with sovereign EAMP handshake.", span: "lg:col-span-3", h: "min-h-[260px]" },
            { code: "WORLDVIEW™", title: "National Situational Awareness", body: "Real-time geospatial intelligence at national scale.", span: "lg:col-span-4", h: "min-h-[220px]" },
            { code: "UNI-SYSTEM™", title: "Sovereign Robotics Architecture", body: "Hardware + software + AI + compliance, unified.", span: "lg:col-span-4", h: "min-h-[220px]" },
            { code: "Flow Graph", title: "National Infrastructure Modelling", body: "Network topology and predictive resilience.", span: "lg:col-span-4", h: "min-h-[220px]" },
          ].map((p) => (
            <div
              key={p.code}
              className={`col-span-12 ${p.span} bg-bbm-bg p-8 ${p.h} relative group hover:bg-bbm-surface transition-colors`}
            >
              <div className="font-mono text-[10px] tracking-meta text-bbm-brass">{p.code}</div>
              <h3 className="font-serif text-2xl md:text-3xl text-bbm-text mt-3 leading-tight">{p.title}</h3>
              <p className="font-sans text-sm text-bbm-sub mt-4 max-w-md leading-relaxed">{p.body}</p>
              <div className="absolute bottom-6 right-6 font-mono text-[10px] tracking-meta text-bbm-sub group-hover:text-bbm-accent transition-colors">
                READ ▸
              </div>
            </div>
          ))}
        </div>

        <div className="mt-10 flex justify-end">
          <Link
            to="/platforms"
            data-testid="home-platforms-link"
            className="font-mono text-[11px] tracking-meta text-bbm-text bbm-link-underline"
          >
            VIEW ALL ELEVEN PLATFORMS ▸
          </Link>
        </div>
      </section>

      {/* DOCTRINE */}
      <section className="relative">
        <div
          className="absolute inset-0 opacity-20"
          style={{
            backgroundImage: `url(${ASSETS.parchment})`,
            backgroundSize: "cover",
            backgroundPosition: "center",
          }}
        />
        <div className="relative max-w-[1440px] mx-auto px-6 lg:px-10 py-28 lg:py-40 grid grid-cols-12 gap-10">
          <div className="col-span-12 lg:col-span-5">
            <SectionHeader chapter="III" eyebrow="THE DOCTRINE" title={<>Built for the<br /><span className="italic text-bbm-brass">decades</span> ahead.</>} />
          </div>
          <div className="col-span-12 lg:col-span-7 font-sans text-base text-bbm-text leading-relaxed space-y-5">
            <p className="bbm-dropcap">
              The studio's doctrine sits squarely within sovereign AI design: critical AI systems for
              Australian government, infrastructure, and civic functions must be built, owned, and
              operated within Australian jurisdiction, with Australian data residency, and free from
              dependency on foreign foundational models.
            </p>
            <p>
              BUILTBY M.E.D operates at the applied layer of this national strategic agenda — not
              building foundational models itself, but constructing the governance, operational, and
              civic intelligence systems that allow governments and enterprises to deploy AI
              sovereignly, compliantly, and at institutional scale.
            </p>
            <p className="text-bbm-sub">
              Auditability, access controls, compliance reporting, and ethical constraint enforcement
              are structural properties — baked into the schema, the data flows, and the agent logic
              from day one.
            </p>
          </div>
        </div>
      </section>

      {/* INVESTOR / NRFC */}
      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 py-28 lg:py-40">
        <div className="grid grid-cols-12 gap-8">
          <div className="col-span-12 lg:col-span-7">
            <SectionHeader
              chapter="IV"
              eyebrow="NRFC · INVESTMENT POSTURE"
              title={<>A <span className="italic text-bbm-brass">$5–8M AUD</span> sovereign capability play.</>}
              lead="A formal proposal submitted to Australia's National Reconstruction Fund Corporation positions BBMEDS to commercialize and deploy its sovereign ecosystem nationally."
            />
            <div className="mt-10 grid grid-cols-2 gap-px bg-bbm-border border border-bbm-border max-w-2xl">
              {[
                { l: "Sovereign systems commercialisation", v: "35%" },
                { l: "Robotics prototyping & manufacturing", v: "30%" },
                { l: "Team expansion · Australian-based", v: "20%" },
                { l: "Infrastructure & scaling", v: "15%" },
              ].map((x) => (
                <div key={x.l} className="bg-bbm-bg p-5">
                  <div className="font-mono text-2xl text-bbm-accent">{x.v}</div>
                  <div className="font-sans text-xs text-bbm-sub mt-1">{x.l}</div>
                </div>
              ))}
            </div>
          </div>
          <div className="col-span-12 lg:col-span-5">
            <div className="border border-bbm-border p-8 bg-bbm-surface">
              <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">36-MONTH TARGET</div>
              <div className="font-serif text-5xl text-bbm-text">A$ 3 – 7M</div>
              <div className="font-sans text-sm text-bbm-sub mt-2">Annual recurring revenue, government & critical infrastructure heavy.</div>
              <div className="bbm-rule my-6" />
              <div className="font-mono text-[10px] tracking-meta text-bbm-sub leading-relaxed">
                Differentiators · 100% Australian-built · unified ecosystem · compliance-first ·
                high switching cost · regulatory moat · vertical integration of hardware + software + AI.
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* FINAL CTA */}
      <section className="border-y border-bbm-border bg-bbm-surface">
        <div className="max-w-[1440px] mx-auto px-6 lg:px-10 py-24 flex flex-col md:flex-row md:items-end md:justify-between gap-8">
          <div>
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">SEEKING · PILOT PARTNERS</div>
            <h3 className="font-serif text-4xl md:text-5xl text-bbm-text leading-tight max-w-2xl">
              Government, defence, or critical infrastructure?<br />
              <span className="italic text-bbm-brass">Step inside the dossier.</span>
            </h3>
          </div>
          <div className="flex gap-3">
            <Link
              to="/pilot"
              data-testid="home-final-cta-pilot"
              className="inline-flex items-center gap-3 px-6 h-12 border border-bbm-accent text-bbm-accent font-mono text-[11px] tracking-meta hover:bg-bbm-accent hover:text-black transition-colors"
            >
              File a pilot directive ▸
            </Link>
            <Link
              to="/dossier"
              className="inline-flex items-center gap-3 px-6 h-12 border border-bbm-border text-bbm-text font-mono text-[11px] tracking-meta hover:border-bbm-text transition-colors"
            >
              Read the dossier
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Home;
