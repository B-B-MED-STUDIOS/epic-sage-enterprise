import { Link } from "react-router-dom";

const Footer = () => {
  return (
    <footer data-testid="site-footer" className="mt-32 border-t border-bbm-border bg-bbm-bg">
      <div className="max-w-[1440px] mx-auto px-6 lg:px-10 py-16 grid grid-cols-12 gap-10">
        <div className="col-span-12 lg:col-span-5">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">
            CLASSIFICATION · PUBLIC RELEASE
          </div>
          <h3 className="font-serif text-3xl text-bbm-text leading-tight">
            BUILTBY <span className="italic text-bbm-brass">M.E.D</span> Studios
          </h3>
          <p className="font-sans text-sm text-bbm-sub mt-4 max-w-md">
            A privately held, sole-trader sovereign systems studio. Designing
            governance-aligned digital infrastructure intended to outlive
            the people who build it.
          </p>
          <div className="mt-8 grid grid-cols-2 gap-x-6 gap-y-2 font-mono text-[11px] text-bbm-sub">
            <div className="tracking-meta text-bbm-brass">ENTITY</div>
            <div>Sole Trader · NSW · Australia</div>
            <div className="tracking-meta text-bbm-brass">ABN</div>
            <div>32 328 806 584</div>
            <div className="tracking-meta text-bbm-brass">REGISTERED</div>
            <div>04 APR 2026</div>
            <div className="tracking-meta text-bbm-brass">HQ</div>
            <div>Hunter Region, NSW</div>
            <div className="tracking-meta text-bbm-brass">FOUNDER</div>
            <div>Matt Eric Dowley</div>
          </div>
        </div>

        <div className="col-span-6 lg:col-span-3">
          <div className="font-mono text-[10px] tracking-meta text-bbm-sub mb-4">CHAPTERS</div>
          <ul className="space-y-2 font-serif text-lg">
            <li><Link className="bbm-link-underline" to="/">Home</Link></li>
            <li><Link className="bbm-link-underline" to="/founder">Founder</Link></li>
            <li><Link className="bbm-link-underline" to="/platforms">Platforms</Link></li>
            <li><Link className="bbm-link-underline" to="/demos">Live Demos</Link></li>
            <li><Link className="bbm-link-underline" to="/dossier">Dossier</Link></li>
            <li><Link className="bbm-link-underline" to="/pilot">Pilot Intake</Link></li>
          </ul>
        </div>

        <div className="col-span-6 lg:col-span-4">
          <div className="font-mono text-[10px] tracking-meta text-bbm-sub mb-4">DOCTRINE</div>
          <blockquote className="font-serif italic text-xl text-bbm-text leading-snug border-l border-bbm-brass pl-5">
            “Sovereign‑grade systems, long‑horizon operational frameworks, and
            infrastructure intended to outlive the people who build it.”
          </blockquote>
          <div className="font-mono text-[10px] tracking-meta text-bbm-sub mt-4">
            — M. E. DOWLEY · FOUNDER
          </div>
        </div>
      </div>

      <div className="border-t border-bbm-border">
        <div className="max-w-[1440px] mx-auto px-6 lg:px-10 py-5 flex flex-col md:flex-row md:items-center md:justify-between gap-2 font-mono text-[10px] tracking-meta text-bbm-sub">
          <div>© BUILTBY M.E.D STUDIOS · {new Date().getFullYear()} · ALL DOCTRINES RESERVED</div>
          <div className="flex items-center gap-4">
            <span className="text-bbm-accent">● SYS.AUTH OK</span>
            <span>· DATA RESIDENCY · AU</span>
            <span>· AUDIT BY DEFAULT</span>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
