import ASSETS from "@/lib/assets";

const Dossier = () => {
  return (
    <div data-testid="page-dossier">
      <section className="relative">
        <div
          className="absolute inset-0 opacity-30"
          style={{ backgroundImage: `url(${ASSETS.parchment})`, backgroundSize: "cover", backgroundPosition: "center" }}
        />
        <div className="relative max-w-[1440px] mx-auto px-6 lg:px-10 pt-20 pb-16">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">
            FILE · 05 / OFFICIAL DOSSIER · PUBLIC RELEASE
          </div>
          <h1 className="font-serif text-5xl md:text-7xl lg:text-[96px] leading-[0.94] text-bbm-text max-w-5xl">
            The complete<br />
            <span className="italic text-bbm-brass">company dossier.</span>
          </h1>
          <div className="mt-8 font-mono text-[11px] tracking-meta text-bbm-sub flex flex-wrap items-center gap-x-6 gap-y-2">
            <span>ABN · 32 328 806 584</span>
            <span>·</span><span>NSW · AUSTRALIA</span>
            <span>·</span><span>SOLE TRADER</span>
            <span>·</span><span>HQ · HUNTER REGION</span>
          </div>
        </div>
      </section>

      <article className="max-w-[920px] mx-auto px-6 lg:px-0 py-16 font-sans text-[16px] text-bbm-text leading-[1.7] space-y-6">
        <h2 className="font-serif text-3xl md:text-4xl text-bbm-text mt-4">Verified Identity & Registration</h2>
        <p className="bbm-dropcap">
          BUILTBY M.E.D Studios is a privately held, sole-trader technology and sovereign systems
          studio founded and directed by Matt Eric Dowley, registered in Australia under the
          Australian Business Register with ABN 32 328 806 584. The trading name “Built By M.E.D
          Studios” was formally listed against that ABN as of 4 April 2026, confirming official
          public business registration.
        </p>
        <p>
          The studio is headquartered in the Hunter Region of New South Wales — a deliberate
          geographic positioning that aligns with growing NSW government
          technology investment, infrastructure corridors, and the emerging Hunter Valley innovation
          and energy transition precincts.
        </p>

        <div className="bbm-divider my-12" />

        <h2 className="font-serif text-3xl md:text-4xl text-bbm-text">Studio Identity & Philosophy</h2>
        <p>
          BBMEDS operates, in the founder's own words, as his “founder‑grade engineering and strategy
          arm,” supporting the development of the studio's two named flagship platforms: EPIC™ and
          S.A.G.E™ — described as “modular intelligence and governance platforms built for
          institutional‑scale adoption.”
        </p>
        <blockquote className="border-l-2 border-bbm-brass pl-6 my-10">
          <p className="font-serif italic text-2xl md:text-3xl text-bbm-text leading-tight">
            “Sovereign capability in AI is a necessity. Australia must urgently develop a national
            strategy to build sovereign AI capability.”
          </p>
          <div className="font-mono text-[10px] tracking-meta text-bbm-sub mt-4">
            — AUSTRALIAN ACADEMY OF SCIENCE · PRODUCTIVITY COMMISSION SUBMISSION · JUNE 2025
          </div>
        </blockquote>
        <p>
          BUILTBY M.E.D positions itself as a practitioner-level answer to this precise national
          policy challenge — building Australian-native, audit-ready, governance-aligned AI systems
          rather than integrating foreign-built general-purpose models into public services.
        </p>

        <div className="bbm-divider my-12" />

        <h2 className="font-serif text-3xl md:text-4xl text-bbm-text">EPIC™ — Operational Intelligence</h2>
        <p>
          EPIC™ targets the layer of government, enterprise and infrastructure operations where
          real-time decision support, compliance tracking and operational visibility intersect. The
          design includes data ingestion, analysis, decision support, and agent coordination layers
          with performance targets including p95 API latency under 200ms and throughput of 10,000
          requests per second.
        </p>

        <h2 className="font-serif text-3xl md:text-4xl text-bbm-text">S.A.G.E™ — Governance Engine</h2>
        <p>
          S.A.G.E™ operates at the governance and multi-agent intelligence layer, designed to make AI
          systems auditable, governable and compliant by default — not through post-hoc review but
          through structural design choices baked into the system's architecture from inception.
          The platform handles policy lifecycle, regulatory intelligence, compliance tracking,
          tenancy management, regional stability monitoring and audit operations.
        </p>

        <div className="bbm-divider my-12" />

        <h2 className="font-serif text-3xl md:text-4xl text-bbm-text">Long-Horizon Doctrine</h2>
        <p>
          One of the most distinctive aspects of BBMEDS's positioning is the explicit emphasis on
          long-horizon digital resilience. This signals a design doctrine that is deliberately
          anti-fragile: systems are built to survive regulatory change, technology generational
          shifts, threat environment evolution and organisational restructuring.
        </p>
        <p>
          By designing for 10–15 year operational durability with governance properties that can
          adapt to changing regulatory requirements — including the anticipated Australian AI Act —
          BBMEDS positions its products as infrastructure-grade rather than software-product-grade
          assets.
        </p>

        <div className="bbm-divider my-12" />

        <h2 className="font-serif text-3xl md:text-4xl text-bbm-text">Market Position · Pilot Strategy</h2>
        <p>
          As of 2026, BBMEDS is in active pilot-seeking mode. The public posture “Seeking Pilot
          Partners | Hunter Valley, NSW” is a deliberate market signal: the studio has passed the
          design and architecture phase and is now looking for institutional partners — local
          councils, NSW Government agencies, health districts, infrastructure operators — willing
          to co-develop or validate the EPIC™ and S.A.G.E™ platforms in real operational
          environments.
        </p>

        <div className="bbm-divider my-12" />

        <h2 className="font-serif text-3xl md:text-4xl text-bbm-text">A Note on Open Questions</h2>
        <p className="text-bbm-sub">
          A rigorous dossier acknowledges its own seams. Public records reflect an ABN active from
          May 2024 with the trading name registered in April 2026, while the founder dates the
          studio's intellectual origin to January 2018 — an eight-year, founder-led design arc
          predating the formal trading name. The studio is pre-commercial as of writing, with
          architecture and demonstration prototypes complete and pilots actively sought. Where
          claims rely on the founder's own statements, they are reproduced here as such — and where
          they reference external policy or registry data, the source is named.
        </p>
        <p className="text-bbm-sub">
          The intent of this dossier is not to manufacture certainty, but to render the studio's
          posture, doctrine and operational architecture legible to government, defence and
          institutional partners considering a pilot engagement.
        </p>
      </article>
    </div>
  );
};

export default Dossier;
