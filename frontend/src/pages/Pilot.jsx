import { useState } from "react";
import { api } from "@/lib/api";
import { toast } from "sonner";
import ASSETS from "@/lib/assets";

const SECTORS = [
  "Federal Government",
  "NSW State Government",
  "Local Government / Council",
  "Defence",
  "Health · LHD",
  "Critical Infrastructure",
  "Emergency Services",
  "Other",
];

const INTERESTS = ["EPIC™", "S.A.G.E™", "EPIC.OS™", "WORLDVIEW™", "UNI-SYSTEM™", "Walk-2-Map™", "CivicLens", "SPMD"];

const Field = ({ label, children, hint }) => (
  <label className="block">
    <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-2 flex items-center gap-2">
      <span>{label}</span>
      {hint && <span className="text-bbm-sub normal-case tracking-normal">{hint}</span>}
    </div>
    {children}
  </label>
);

const baseInput = "w-full bg-transparent border-b border-bbm-border focus:border-bbm-accent outline-none font-sans text-base text-bbm-text py-2 placeholder:text-bbm-sub";

const Pilot = () => {
  const [form, setForm] = useState({
    organisation: "",
    contact_name: "",
    role: "",
    email: "",
    sector: SECTORS[0],
    interest: [],
    timeline: "Q1 2027",
    classification_brief: "",
  });
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(null);

  const toggleInterest = (k) => {
    setForm((f) => ({
      ...f,
      interest: f.interest.includes(k) ? f.interest.filter((x) => x !== k) : [...f.interest, k],
    }));
  };

  const submit = async (e) => {
    e.preventDefault();
    if (!form.organisation || !form.contact_name || !form.email || !form.classification_brief) {
      toast.error("Required fields missing");
      return;
    }
    setSubmitting(true);
    try {
      const res = await api.post("/pilot-intake", form);
      setSubmitted(res.data);
      toast.success("Directive sealed", { description: `Reference · ${res.data.id.slice(0, 8).toUpperCase()}` });
    } catch (err) {
      toast.error("Transmission failed", { description: err?.response?.data?.detail || err.message });
    } finally {
      setSubmitting(false);
    }
  };

  if (submitted) {
    return (
      <div data-testid="page-pilot" className="max-w-[1440px] mx-auto px-6 lg:px-10 pt-24 pb-28">
        <div className="border border-bbm-accent bg-bbm-surface p-10 max-w-3xl">
          <div className="font-mono text-[10px] tracking-meta text-bbm-accent mb-4">DIRECTIVE · SEALED</div>
          <h2 className="font-serif text-4xl md:text-5xl text-bbm-text">Your pilot directive has been received.</h2>
          <p className="font-sans text-bbm-sub mt-6 leading-relaxed">
            The studio will respond personally within seven working days. All intake records are
            sealed into the sovereign audit ledger. Your reference is recorded below.
          </p>
          <div className="bbm-rule my-8" />
          <div className="font-mono text-xs grid grid-cols-3 gap-y-3 gap-x-4 text-bbm-text">
            <div className="text-bbm-brass tracking-meta text-[10px]">REFERENCE</div>
            <div className="col-span-2">{submitted.id.toUpperCase()}</div>
            <div className="text-bbm-brass tracking-meta text-[10px]">ORGANISATION</div>
            <div className="col-span-2">{submitted.organisation}</div>
            <div className="text-bbm-brass tracking-meta text-[10px]">SECTOR</div>
            <div className="col-span-2">{submitted.sector}</div>
            <div className="text-bbm-brass tracking-meta text-[10px]">INTEREST</div>
            <div className="col-span-2">{submitted.interest.join(" · ") || "—"}</div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div data-testid="page-pilot">
      <section className="relative">
        <div
          className="absolute inset-0 opacity-20"
          style={{ backgroundImage: `url(${ASSETS.brutalist1})`, backgroundSize: "cover", backgroundPosition: "center" }}
        />
        <div className="relative max-w-[1440px] mx-auto px-6 lg:px-10 pt-20 pb-16">
          <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">
            FILE · 06 / PILOT INTAKE
          </div>
          <h1 className="font-serif text-5xl md:text-7xl lg:text-[88px] leading-[0.95] text-bbm-text max-w-5xl">
            File a pilot directive.<br />
            <span className="italic text-bbm-brass">No marketing. No noise.</span>
          </h1>
          <p className="mt-6 font-sans text-base md:text-lg text-bbm-sub max-w-2xl leading-relaxed">
            The studio engages a small number of institutional partners each year. Submissions are
            read personally by the founder and triaged into a structured pilot pathway.
          </p>
        </div>
      </section>

      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 pb-28 grid grid-cols-12 gap-10">
        <div className="col-span-12 lg:col-span-4">
          <div className="border border-bbm-border bg-bbm-surface p-6">
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">WHAT QUALIFIES</div>
            <ul className="font-sans text-sm text-bbm-text space-y-3 leading-relaxed">
              <li>· Australian federal, state, or territory agency</li>
              <li>· NSW local government / regional council</li>
              <li>· Defence prime, integrator, or capability sponsor</li>
              <li>· Critical infrastructure operator</li>
              <li>· Health district or emergency service</li>
              <li>· Allied sovereign capability research body</li>
            </ul>
            <div className="bbm-rule my-5" />
            <div className="font-mono text-[10px] tracking-meta text-bbm-sub leading-relaxed">
              The studio does not respond to inbound vendor pitches, generic agency RFPs, or
              speculative partnership requests outside the defined sovereign capability scope.
            </div>
          </div>

          <div className="mt-6 border border-bbm-border bg-bbm-bg p-6">
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">DIRECT CHANNEL</div>
            <div className="font-mono text-sm text-bbm-text">M. E. Dowley · Founder</div>
            <div className="font-mono text-xs text-bbm-sub mt-1">Hunter Region, NSW</div>
            <div className="font-mono text-xs text-bbm-accent mt-2">Routed via this intake only</div>
          </div>
        </div>

        <form onSubmit={submit} data-testid="pilot-form" className="col-span-12 lg:col-span-8 grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-8 border border-bbm-border bg-bbm-bg p-8 md:p-10">
          <Field label="ORGANISATION">
            <input
              data-testid="pilot-input-organisation"
              required
              value={form.organisation}
              onChange={(e) => setForm({ ...form, organisation: e.target.value })}
              placeholder="e.g. Hunter New England LHD"
              className={baseInput}
            />
          </Field>
          <Field label="SECTOR">
            <select
              data-testid="pilot-input-sector"
              value={form.sector}
              onChange={(e) => setForm({ ...form, sector: e.target.value })}
              className={`${baseInput} appearance-none cursor-pointer`}
            >
              {SECTORS.map((s) => <option key={s} value={s} className="bg-bbm-bg text-bbm-text">{s}</option>)}
            </select>
          </Field>
          <Field label="CONTACT NAME">
            <input
              data-testid="pilot-input-name"
              required
              value={form.contact_name}
              onChange={(e) => setForm({ ...form, contact_name: e.target.value })}
              className={baseInput}
            />
          </Field>
          <Field label="ROLE">
            <input
              data-testid="pilot-input-role"
              required
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value })}
              placeholder="e.g. Director, Digital Health"
              className={baseInput}
            />
          </Field>
          <Field label="EMAIL · INSTITUTIONAL">
            <input
              data-testid="pilot-input-email"
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className={baseInput}
            />
          </Field>
          <Field label="TIMELINE">
            <input
              data-testid="pilot-input-timeline"
              value={form.timeline}
              onChange={(e) => setForm({ ...form, timeline: e.target.value })}
              className={baseInput}
            />
          </Field>

          <div className="md:col-span-2">
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">INSTRUMENTS OF INTEREST</div>
            <div className="flex flex-wrap gap-2">
              {INTERESTS.map((k) => (
                <button
                  key={k}
                  type="button"
                  data-testid={`pilot-interest-${k}`}
                  onClick={() => toggleInterest(k)}
                  className={`font-mono text-[11px] tracking-meta px-3 py-1.5 border transition-colors ${
                    form.interest.includes(k)
                      ? "border-bbm-accent text-bbm-accent bg-bbm-accent/5"
                      : "border-bbm-border text-bbm-sub hover:text-bbm-text hover:border-bbm-borderHi"
                  }`}
                >
                  {k}
                </button>
              ))}
            </div>
          </div>

          <div className="md:col-span-2">
            <Field label="CLASSIFICATION BRIEF" hint="· what problem are you solving, and where">
              <textarea
                data-testid="pilot-input-brief"
                required
                rows={5}
                value={form.classification_brief}
                onChange={(e) => setForm({ ...form, classification_brief: e.target.value })}
                placeholder="Describe the operational environment, decision surface, and the sovereign capability gap you are addressing."
                className={`${baseInput} resize-none`}
              />
            </Field>
          </div>

          <div className="md:col-span-2 flex flex-col md:flex-row md:items-center md:justify-between gap-4 border-t border-bbm-border pt-6">
            <div className="font-mono text-[10px] tracking-meta text-bbm-sub max-w-md">
              By transmitting this directive, you acknowledge that all intake metadata is sealed
              into the sovereign audit ledger and read personally by the founder.
            </div>
            <button
              type="submit"
              disabled={submitting}
              data-testid="pilot-submit"
              className="inline-flex items-center justify-center gap-3 px-8 h-12 border border-bbm-accent text-bbm-accent font-mono text-[11px] tracking-meta hover:bg-bbm-accent hover:text-black disabled:opacity-40 transition-colors"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-bbm-accent bbm-pulse" />
              {submitting ? "TRANSMITTING…" : "TRANSMIT DIRECTIVE ▸"}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
};

export default Pilot;
