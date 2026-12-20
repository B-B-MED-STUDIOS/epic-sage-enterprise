import ASSETS from "@/lib/assets";
import SectionHeader from "@/components/ui-custom/SectionHeader";
import { Link } from "react-router-dom";

const Founder = () => {
  return (
    <div data-testid="page-founder">
      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 pt-20 pb-10">
        <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">
          FILE · 02 / THE FOUNDER · MATT ERIC DOWLEY
        </div>
        <h1 className="font-serif text-5xl md:text-7xl lg:text-[96px] leading-[0.96] text-bbm-text max-w-5xl">
          A founder-led studio,<br />
          <span className="italic text-bbm-brass">eight years in the workshop.</span>
        </h1>
      </section>

      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 grid grid-cols-12 gap-8 mt-8">
        <div className="col-span-12 lg:col-span-5">
          <div
            className="aspect-[3/4] bg-cover bg-center border border-bbm-border"
            style={{ backgroundImage: `url(${ASSETS.library1})` }}
            data-testid="founder-portrait"
          />
          <div className="mt-4 font-mono text-[10px] tracking-meta text-bbm-sub">
            FIG. 01 · THE WORKSHOP · PRIVATE LIBRARY · HUNTER REGION, NSW
          </div>
        </div>

        <div className="col-span-12 lg:col-span-7 font-sans text-bbm-text leading-relaxed text-[15.5px]">
          <p className="bbm-dropcap text-lg">
            Matt Eric Dowley carries the titles of Founder, Director, and Systems Architect of BUILTBY
            M.E.D. He builds, in his own words, “deployment-ready digital infrastructure, civic
            technology solutions, and operational intelligence systems across the Hunter Valley and
            NSW.”
          </p>
          <p className="mt-5 text-bbm-sub">
            Founded in <span className="text-bbm-text">January 2018</span>, the studio moved through a
            prolonged build-and-design phase before the formal trading name was listed against ABN
            32 328 806 584 on <span className="text-bbm-text">4 April 2026</span>. The result is an
            architecturally complete sovereign systems ecosystem now entering its operational chapter.
          </p>
          <p className="mt-5">
            His professional positioning explicitly names his specialisations as
            <span className="text-bbm-brass"> operational control frameworks, auditability,
            governance-by-design, and long-horizon digital resilience</span> — language that places
            him firmly in the intersection of enterprise-grade systems architecture and
            government/public-sector technology delivery.
          </p>
          <p className="mt-5 text-bbm-sub">
            Dowley's background spans the full vertical stack: AI platform architecture,
            compliance-aligned system design, developer ecosystem enablement, and what he terms
            “narrative-driven procurement strategy” — systems designed with built-in documentation
            and justification logic suitable for government procurement processes.
          </p>

          <div className="mt-10 border-l-2 border-bbm-brass pl-6">
            <blockquote className="font-serif italic text-2xl md:text-3xl text-bbm-text leading-tight">
              “I've been building Built By M.E.D, designing sovereign‑grade systems, long‑horizon
              operational frameworks, and infrastructure intended to outlive the people who build it.”
            </blockquote>
            <div className="font-mono text-[10px] tracking-meta text-bbm-sub mt-4">
              — M. E. DOWLEY · LINKEDIN · MARCH 2026
            </div>
          </div>
        </div>
      </section>

      {/* TIMELINE */}
      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 py-28 lg:py-40">
        <SectionHeader
          chapter="—"
          eyebrow="EIGHT-YEAR ARC"
          title={<>From <span className="italic text-bbm-brass">workshop</span> to sovereign systems studio.</>}
        />

        <div className="mt-16 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-px bg-bbm-border border border-bbm-border">
          {[
            { d: "JAN · 2018", t: "Studio founded", b: "Matt Eric Dowley begins what becomes BUILTBY M.E.D — an in-house architecture and strategy practice." },
            { d: "MAY · 2024", t: "ABN activated", b: "ABN 32 328 806 584 registered against Matt Eric Dowley, sole trader." },
            { d: "2023 – 2026", t: "Ecosystem architecture", b: "Architectural completion of EPIC™, S.A.G.E™, EPIC.OS™, WORLDVIEW™, UNI-SYSTEM™ and field-layer instruments." },
            { d: "APR · 2026", t: "Trading name registered", b: "“Built By M.E.D Studios” listed against the ABN; studio enters its operational chapter." },
          ].map((x) => (
            <div key={x.d} className="bg-bbm-bg p-7 min-h-[210px]">
              <div className="font-mono text-[10px] tracking-meta text-bbm-brass">{x.d}</div>
              <div className="font-serif text-2xl text-bbm-text mt-2 leading-snug">{x.t}</div>
              <div className="font-sans text-sm text-bbm-sub mt-3 leading-relaxed">{x.b}</div>
            </div>
          ))}
        </div>
      </section>

      {/* IDENTITY CARD */}
      <section className="border-y border-bbm-border bg-bbm-surface">
        <div className="max-w-[1440px] mx-auto px-6 lg:px-10 py-20 grid grid-cols-12 gap-8">
          <div className="col-span-12 lg:col-span-7">
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">
              VERIFIED IDENTITY · AUSTRALIAN BUSINESS REGISTER
            </div>
            <h3 className="font-serif text-3xl md:text-5xl text-bbm-text leading-tight">
              A formal, registered <span className="italic text-bbm-brass">sole-trader</span> sovereign systems studio.
            </h3>
            <p className="font-sans text-bbm-sub mt-6 max-w-xl leading-relaxed">
              BBMEDS operates as a sole-trader enterprise, placing the founder as legal, commercial,
              and operational head of the organisation. The studio is headquartered in North
              Rothbury, within the broader Hunter Valley / Newcastle technology ecosystem.
            </p>
          </div>
          <div className="col-span-12 lg:col-span-5">
            <div className="border border-bbm-border bg-bbm-bg p-8 font-mono text-[12px]">
              <div className="grid grid-cols-3 gap-y-3 gap-x-4">
                <div className="text-bbm-brass tracking-meta text-[10px]">ENTITY</div>
                <div className="col-span-2 text-bbm-text">DOWLEY, MATT ERIC</div>
                <div className="text-bbm-brass tracking-meta text-[10px]">TYPE</div>
                <div className="col-span-2 text-bbm-text">Individual / Sole Trader</div>
                <div className="text-bbm-brass tracking-meta text-[10px]">ABN</div>
                <div className="col-span-2 text-bbm-text">32 328 806 584</div>
                <div className="text-bbm-brass tracking-meta text-[10px]">TRADING AS</div>
                <div className="col-span-2 text-bbm-text">Built By M.E.D Studios</div>
                <div className="text-bbm-brass tracking-meta text-[10px]">REGISTERED</div>
                <div className="col-span-2 text-bbm-text">04 APR 2026</div>
                <div className="text-bbm-brass tracking-meta text-[10px]">JURISDICTION</div>
                <div className="col-span-2 text-bbm-text">NSW · Australia</div>
                <div className="text-bbm-brass tracking-meta text-[10px]">HQ</div>
                <div className="col-span-2 text-bbm-text">Hunter Region · NSW</div>
              </div>
              <div className="bbm-rule my-5" />
              <div className="text-[10px] tracking-meta text-bbm-sub">
                EXTRACTED FROM PUBLIC RECORDS · ABR LOOKUP
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 py-28 grid grid-cols-12 gap-8">
        <div className="col-span-12 lg:col-span-6">
          <div
            className="aspect-[4/5] bg-cover bg-center border border-bbm-border"
            style={{ backgroundImage: `url(${ASSETS.library2})` }}
          />
        </div>
        <div className="col-span-12 lg:col-span-6 flex flex-col justify-center">
          <SectionHeader
            chapter="—"
            eyebrow="THE PHILOSOPHY"
            title={<>Governance is not a <span className="italic text-bbm-brass">layer</span>. It is the schema.</>}
          />
          <p className="font-sans text-base text-bbm-text mt-6 leading-relaxed">
            BBMEDS does not build systems and then layer compliance on top. Auditability, access
            controls, compliance reporting, and ethical constraint enforcement are structural
            properties — baked into the data flow, agent logic, and protocol layer from inception.
          </p>
          <p className="font-sans text-base text-bbm-sub mt-4 leading-relaxed">
            This is a technically demanding and commercially differentiated approach. It requires the
            builder to hold simultaneously: deep technical architecture knowledge, an understanding
            of Australian government procurement requirements, familiarity with emerging AI
            regulation frameworks, and operational domain knowledge in the civic and infrastructure
            sectors.
          </p>
          <div className="mt-8 flex gap-3">
            <Link to="/platforms" className="inline-flex items-center gap-3 px-6 h-11 border border-bbm-accent text-bbm-accent font-mono text-[11px] tracking-meta hover:bg-bbm-accent hover:text-black transition-colors">
              See the instruments ▸
            </Link>
            <Link to="/dossier" className="inline-flex items-center gap-3 px-6 h-11 border border-bbm-border text-bbm-text font-mono text-[11px] tracking-meta hover:border-bbm-text transition-colors">
              Read the dossier
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Founder;
