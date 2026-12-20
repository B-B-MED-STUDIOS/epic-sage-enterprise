import { NavLink, Link, useLocation } from "react-router-dom";
import { useEffect, useState } from "react";

const NAV = [
  { to: "/", label: "I · Home", short: "Home" },
  { to: "/founder", label: "II · Founder", short: "Founder" },
  { to: "/platforms", label: "III · Platforms", short: "Platforms" },
  { to: "/demos", label: "IV · Live Demos", short: "Live" },
  { to: "/dossier", label: "V · Dossier", short: "Dossier" },
  { to: "/pilot", label: "VI · Pilot Intake", short: "Pilot" },
  { to: "/uniforce", label: "VII · UNI-FORCE", short: "UNI-FORCE" },
];

const Navbar = () => {
  const loc = useLocation();
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    onScroll();
    window.addEventListener("scroll", onScroll);
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => { setMobileOpen(false); }, [loc.pathname]);

  return (
    <header
      data-testid="site-navbar"
      className={`fixed top-0 left-0 right-0 z-50 transition-colors duration-300 ${
        scrolled ? "bg-bbm-bg/90 backdrop-blur-md border-b border-bbm-border" : "bg-transparent"
      }`}
    >
      <div className="max-w-[1440px] mx-auto px-6 lg:px-10 h-16 flex items-center justify-between">
        <Link to="/" data-testid="brand-mark" className="flex items-center gap-3 group">
          <span className="font-mono text-[10px] tracking-meta text-bbm-brass">BBMEDS</span>
          <span className="hidden md:inline font-serif text-xl text-bbm-text leading-none">
            BUILTBY <span className="italic text-bbm-brass">M.E.D</span> Studios
          </span>
        </Link>

        <nav className="hidden lg:flex items-center gap-7">
          {NAV.map((n) => (
            <NavLink
              key={n.to}
              to={n.to}
              data-testid={`nav-${n.short.toLowerCase()}`}
              className={({ isActive }) =>
                `font-mono text-[11px] tracking-meta bbm-link-underline transition-colors ${
                  isActive ? "text-bbm-accent" : "text-bbm-sub hover:text-bbm-text"
                }`
              }
            >
              {n.label}
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-3">
          <Link
            to="/pilot"
            data-testid="nav-pilot-cta"
            className="hidden md:inline-flex items-center gap-2 px-4 h-9 border border-bbm-accent text-bbm-accent font-mono text-[11px] tracking-meta hover:bg-bbm-accent hover:text-black transition-colors"
          >
            <span className="inline-block w-1.5 h-1.5 rounded-full bg-bbm-accent bbm-pulse" />
            Apply as Pilot
          </Link>
          <button
            data-testid="nav-mobile-toggle"
            className="lg:hidden font-mono text-[11px] tracking-meta text-bbm-text border border-bbm-border px-3 h-9"
            onClick={() => setMobileOpen((s) => !s)}
          >
            {mobileOpen ? "CLOSE" : "MENU"}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="lg:hidden bg-bbm-bg border-t border-bbm-border">
          <div className="px-6 py-4 flex flex-col gap-3">
            {NAV.map((n) => (
              <NavLink
                key={n.to}
                to={n.to}
                className={({ isActive }) =>
                  `font-mono text-xs tracking-meta py-2 ${
                    isActive ? "text-bbm-accent" : "text-bbm-text"
                  }`
                }
              >
                {n.label}
              </NavLink>
            ))}
          </div>
        </div>
      )}
    </header>
  );
};

export default Navbar;
