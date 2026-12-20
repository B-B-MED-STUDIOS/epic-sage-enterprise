import { useCallback, useEffect, useState } from "react";
import { toast } from "sonner";

/*
 * UNI-FORCE talks to the backend at its ROOT paths (e.g. /uniforce/status).
 * The shared axios instance in src/lib/api.js now also points at the root
 * (it used to append /api, which the backend does not serve). This page
 * keeps its own fetch-based client for its operator-token and plain-English
 * error handling, and builds its base from REACT_APP_BACKEND_URL with no
 * /api suffix.
 */
const BACKEND =
  process.env.REACT_APP_BACKEND_URL || "http://127.0.0.1:8000";

const OPERATOR_NEEDED =
  "Operator sign-in needed — enter the operator token to run this action.";

// Turn a failed fetch into plain English. Reads work without a token;
// writes need an operator Bearer token and return 401 without one.
const plainError = async (res, what) => {
  if (!res) {
    return `The backend could not be reached while ${what}. Check the backend is running, then try again.`;
  }
  if (res.status === 401) return OPERATOR_NEEDED;
  if (res.status === 404) return `That ${what} was not found on the backend.`;
  let detail = "";
  try {
    const body = await res.clone().json();
    detail = body?.detail || body?.message || "";
  } catch {
    detail = "";
  }
  if (res.status === 400) {
    return detail
      ? `The backend did not accept that request: ${detail}`
      : `The backend did not accept that request while ${what}. Check the fields and try again.`;
  }
  return detail
    ? `The backend returned an error while ${what} (${res.status}): ${detail}`
    : `The backend returned an error while ${what} (${res.status}). Try again.`;
};

const callApi = async (path, { method = "GET", body, token } = {}) => {
  const headers = { "Content-Type": "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;
  let res;
  try {
    res = await fetch(`${BACKEND}${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error("unreachable");
  }
  if (!res.ok) {
    const err = new Error(await plainError(res, method === "GET" ? "loading this" : "sending this"));
    err.status = res.status;
    throw err;
  }
  return res.json();
};

const SEVERITY_STYLE = {
  Critical: "text-red-400 border-red-400/60",
  High: "text-amber-400 border-amber-400/60",
  Medium: "text-yellow-200 border-yellow-200/60",
  Low: "text-emerald-400 border-emerald-400/60",
};

const RISK_STYLE = {
  Critical: "text-red-400",
  High: "text-amber-400",
  Medium: "text-yellow-200",
  Low: "text-emerald-400",
};

const SectionTitle = ({ kicker, title, children }) => (
  <div className="mb-6">
    <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">{kicker}</div>
    <h2 className="font-serif text-3xl md:text-4xl text-bbm-text">{title}</h2>
    {children && <p className="mt-3 font-sans text-sm text-bbm-sub leading-relaxed max-w-2xl">{children}</p>}
  </div>
);

const ErrorBox = ({ message, onRetry }) => (
  <div className="border border-red-400/50 bg-red-400/5 p-5">
    <div className="font-mono text-[10px] tracking-meta text-red-400 mb-2">COULD NOT LOAD</div>
    <p className="font-sans text-sm text-bbm-text leading-relaxed">{message}</p>
    {onRetry && (
      <button
        type="button"
        onClick={onRetry}
        className="mt-4 font-mono text-[11px] tracking-meta px-4 h-9 border border-bbm-accent text-bbm-accent hover:bg-bbm-accent hover:text-black transition-colors"
      >
        TRY AGAIN
      </button>
    )}
  </div>
);

const Loading = ({ label }) => (
  <div className="font-mono text-[11px] tracking-meta text-bbm-sub py-6">
    <span className="inline-block w-1.5 h-1.5 rounded-full bg-bbm-accent bbm-pulse mr-2" />
    {label || "LOADING…"}
  </div>
);

const baseInput =
  "w-full bg-transparent border-b border-bbm-border focus:border-bbm-accent outline-none font-sans text-base text-bbm-text py-2 placeholder:text-bbm-sub";

const UniForce = () => {
  // Operator token: component state only. Never stored, never logged, never hardcoded.
  const [token, setToken] = useState("");

  const [status, setStatus] = useState(null);
  const [statusError, setStatusError] = useState("");
  const [statusLoading, setStatusLoading] = useState(true);

  const [threats, setThreats] = useState([]);
  const [threatsError, setThreatsError] = useState("");
  const [threatsLoading, setThreatsLoading] = useState(true);
  const [details, setDetails] = useState({});
  const [selectedId, setSelectedId] = useState(null);
  const [detailError, setDetailError] = useState("");
  const [detailLoading, setDetailLoading] = useState(false);

  const [playbooks, setPlaybooks] = useState([]);
  const [playbooksError, setPlaybooksError] = useState("");
  const [playbooksLoading, setPlaybooksLoading] = useState(true);

  const [signalType, setSignalType] = useState("");
  const [signalDesc, setSignalDesc] = useState("");
  const [signalSite, setSignalSite] = useState("Pilot site");
  const [checkedIndicators, setCheckedIndicators] = useState([]);
  const [evalResult, setEvalResult] = useState(null);
  const [evalError, setEvalError] = useState("");
  const [evaluating, setEvaluating] = useState(false);

  const [postureSite, setPostureSite] = useState("Pilot site");
  const [posture, setPosture] = useState(null);
  const [postureError, setPostureError] = useState("");
  const [postureLoading, setPostureLoading] = useState(false);
  const [postureSaving, setPostureSaving] = useState(null);

  const loadStatus = useCallback(async () => {
    setStatusLoading(true);
    setStatusError("");
    try {
      setStatus(await callApi("/uniforce/status"));
    } catch (err) {
      setStatusError(err.message);
    } finally {
      setStatusLoading(false);
    }
  }, []);

  const loadThreats = useCallback(async () => {
    setThreatsLoading(true);
    setThreatsError("");
    try {
      const data = await callApi("/uniforce/threats");
      setThreats(data.threats || []);
      // Pull each threat's full detail in the background so its indicators
      // and playbook are ready when selected, and so the signal form can
      // offer every threat's indicators grouped by threat.
      (data.threats || []).forEach(async (t) => {
        try {
          const detail = await callApi(`/uniforce/threats/${t.id}`);
          setDetails((d) => ({ ...d, [t.id]: detail }));
        } catch {
          // A single detail failing must not break the threat list.
        }
      });
    } catch (err) {
      setThreatsError(err.message);
    } finally {
      setThreatsLoading(false);
    }
  }, []);

  const loadPlaybooks = useCallback(async () => {
    setPlaybooksLoading(true);
    setPlaybooksError("");
    try {
      const data = await callApi("/uniforce/playbooks");
      setPlaybooks(data.playbooks || []);
    } catch (err) {
      setPlaybooksError(err.message);
    } finally {
      setPlaybooksLoading(false);
    }
  }, []);

  const loadPosture = useCallback(async (site) => {
    const s = (site || "").trim();
    if (!s) {
      setPostureError("Enter a site name first.");
      return;
    }
    setPostureLoading(true);
    setPostureError("");
    try {
      setPosture(await callApi(`/uniforce/posture/${encodeURIComponent(s)}`));
    } catch (err) {
      setPostureError(err.message);
      setPosture(null);
    } finally {
      setPostureLoading(false);
    }
  }, []);

  useEffect(() => {
    loadStatus();
    loadThreats();
    loadPlaybooks();
    loadPosture("Pilot site");
  }, [loadStatus, loadThreats, loadPlaybooks, loadPosture]);

  const selectThreat = async (id) => {
    setSelectedId(id);
    setDetailError("");
    if (details[id]) return;
    setDetailLoading(true);
    try {
      const detail = await callApi(`/uniforce/threats/${id}`);
      setDetails((d) => ({ ...d, [id]: detail }));
    } catch (err) {
      setDetailError(err.message);
    } finally {
      setDetailLoading(false);
    }
  };

  const toggleIndicator = (id) => {
    setCheckedIndicators((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  };

  const submitSignal = async (e) => {
    e.preventDefault();
    setEvalError("");
    setEvalResult(null);
    if (!token) {
      setEvalError(OPERATOR_NEEDED);
      return;
    }
    if (!signalType.trim() || !signalDesc.trim()) {
      setEvalError("Fill in the signal type and a short description before checking the signal.");
      return;
    }
    setEvaluating(true);
    try {
      const result = await callApi("/uniforce/evaluate-signal", {
        method: "POST",
        token,
        body: {
          signal_type: signalType.trim(),
          description: signalDesc.trim(),
          indicators: checkedIndicators,
          site: signalSite.trim() || "Pilot site",
        },
      });
      setEvalResult(result);
      toast.success("Signal evaluated", {
        description: `${result.threat_name} · ${result.risk_level} (${result.risk_score})`,
      });
    } catch (err) {
      setEvalError(err.message);
    } finally {
      setEvaluating(false);
    }
  };

  const toggleChecklist = async (itemId, done) => {
    if (!token) {
      toast.error(OPERATOR_NEEDED);
      return;
    }
    const site = (posture?.site || postureSite).trim();
    setPostureSaving(itemId);
    try {
      const updated = await callApi(`/uniforce/posture/${encodeURIComponent(site)}/checklist`, {
        method: "POST",
        token,
        body: { item_id: itemId, done },
      });
      setPosture(updated);
    } catch (err) {
      toast.error("Checklist update failed", { description: err.message });
    } finally {
      setPostureSaving(null);
    }
  };

  const selected = selectedId ? details[selectedId] : null;
  const selectedSummary = selectedId
    ? threats.find((t) => t.id === selectedId)
    : null;
  const proposed = threats.find((t) => {
    const d = details[t.id];
    return d?.first_threat_proposed === true;
  });

  return (
    <div data-testid="page-uniforce">
      {/* Header */}
      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 pt-20 pb-10">
        <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-4">
          FILE · 07 / UNI-FORCE CONSOLE
        </div>
        {statusLoading ? (
          <Loading label="CHECKING SERVICE STATUS…" />
        ) : statusError ? (
          <ErrorBox message={statusError} onRetry={loadStatus} />
        ) : status ? (
          <>
            <h1 className="font-serif text-5xl md:text-7xl lg:text-[88px] leading-[0.95] text-bbm-text max-w-5xl">
              {status.service}
              <span className="italic text-bbm-brass block text-3xl md:text-5xl mt-4">
                {status.full_name}
              </span>
            </h1>
            <div className="mt-8 flex flex-wrap items-center gap-3">
              <span className="font-mono text-[11px] tracking-meta px-3 py-1.5 border border-bbm-accent text-bbm-accent">
                STATUS · {status.status}
              </span>
              <span className="font-mono text-[11px] tracking-meta px-3 py-1.5 border border-bbm-border text-bbm-text">
                CERTIFICATION · {status.certification}
              </span>
              <span className="font-mono text-[11px] tracking-meta px-3 py-1.5 border border-bbm-border text-bbm-text">
                THREATS TRACKED · {status.threats}
              </span>
            </div>
            {status.note && (
              <p className="mt-6 font-sans text-base md:text-lg text-bbm-sub max-w-2xl leading-relaxed">
                {status.note}
              </p>
            )}
            <p className="mt-4 font-mono text-[11px] tracking-meta text-bbm-brass leading-relaxed max-w-2xl">
              PROTOTYPE — PRE-SEED. NO PILOT, NO CUSTOMER, NO CERTIFICATION. THE FIRST THREAT IS
              PROPOSED ONLY; MATT DECIDES.
            </p>
          </>
        ) : null}
      </section>

      <section className="max-w-[1440px] mx-auto px-6 lg:px-10 pb-28 grid grid-cols-12 gap-10">
        {/* Threat list + detail */}
        <div className="col-span-12 lg:col-span-7">
          <SectionTitle kicker="THREAT LIBRARY" title="Known threats.">
            Every threat below comes from the UNI-FORCE backend. Select one to read how it works,
            what to watch for, and the response playbook.
          </SectionTitle>

          {threatsLoading ? (
            <Loading label="LOADING THREATS…" />
          ) : threatsError ? (
            <ErrorBox message={threatsError} onRetry={loadThreats} />
          ) : threats.length === 0 ? (
            <p className="font-sans text-sm text-bbm-sub">No threats are tracked yet.</p>
          ) : (
            <div className="space-y-3">
              {threats.map((t) => {
                const isProposed = details[t.id]?.first_threat_proposed === true;
                const active = selectedId === t.id;
                return (
                  <button
                    key={t.id}
                    type="button"
                    data-testid={`uniforce-threat-${t.id}`}
                    onClick={() => selectThreat(t.id)}
                    className={`w-full text-left border p-5 transition-colors ${
                      active
                        ? "border-bbm-accent bg-bbm-surface"
                        : "border-bbm-border bg-bbm-bg hover:border-bbm-borderHi"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <div className="font-serif text-xl text-bbm-text">{t.name}</div>
                      <span
                        className={`font-mono text-[10px] tracking-meta px-2 py-1 border ${
                          SEVERITY_STYLE[t.severity] || "text-bbm-sub border-bbm-border"
                        }`}
                      >
                        {t.severity}
                      </span>
                    </div>
                    <div className="font-mono text-[10px] tracking-meta text-bbm-brass mt-2">
                      {t.category}
                      {t.targets?.length ? ` · TARGETS ${t.targets.join(" · ")}` : ""}
                    </div>
                    <p className="font-sans text-sm text-bbm-sub mt-3 leading-relaxed">{t.summary}</p>
                    {isProposed && (
                      <div className="mt-3 font-mono text-[10px] tracking-meta text-bbm-accent">
                        ★ PROPOSED FIRST THREAT — MATT DECIDES
                      </div>
                    )}
                  </button>
                );
              })}
            </div>
          )}

          {selectedId && (
            <div className="mt-8 border border-bbm-accent bg-bbm-surface p-6 md:p-8" data-testid="uniforce-threat-detail">
              {detailLoading ? (
                <Loading label="LOADING THREAT DETAIL…" />
              ) : detailError ? (
                <ErrorBox message={detailError} onRetry={() => selectThreat(selectedId)} />
              ) : selected ? (
                <>
                  <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">
                    THREAT DETAIL · {selected.name}
                  </div>
                  {selected.how_it_works && (
                    <>
                      <h3 className="font-serif text-2xl text-bbm-text">How it works</h3>
                      <p className="font-sans text-sm text-bbm-sub mt-3 leading-relaxed">
                        {selected.how_it_works}
                      </p>
                    </>
                  )}
                  {selected.warning_signs?.length > 0 && (
                    <>
                      <h3 className="font-serif text-2xl text-bbm-text mt-8">Warning signs</h3>
                      <ul className="font-sans text-sm text-bbm-text mt-3 space-y-2 leading-relaxed">
                        {selected.warning_signs.map((w) => (
                          <li key={w}>· {w}</li>
                        ))}
                      </ul>
                    </>
                  )}
                  {selected.indicators?.length > 0 && (
                    <>
                      <h3 className="font-serif text-2xl text-bbm-text mt-8">Indicators</h3>
                      <ul className="font-sans text-sm text-bbm-text mt-3 space-y-2 leading-relaxed">
                        {selected.indicators.map((ind) => (
                          <li key={ind.id} className="flex justify-between gap-4">
                            <span>· {ind.label}</span>
                            <span className="font-mono text-xs text-bbm-brass whitespace-nowrap">
                              WEIGHT {ind.weight}
                            </span>
                          </li>
                        ))}
                      </ul>
                    </>
                  )}
                  {selected.playbook && (
                    <>
                      <div className="bbm-rule my-8" />
                      <h3 className="font-serif text-2xl text-bbm-text">
                        Playbook · {selected.playbook.title}
                      </h3>
                      <ol className="mt-4 space-y-4">
                        {selected.playbook.steps.map((s) => (
                          <li key={s.step} className="flex gap-4">
                            <span className="font-mono text-xs text-bbm-accent pt-1 shrink-0">
                              {String(s.step).padStart(2, "0")}
                            </span>
                            <span className="font-sans text-sm text-bbm-text leading-relaxed">
                              {s.detail}
                            </span>
                          </li>
                        ))}
                      </ol>
                    </>
                  )}
                </>
              ) : selectedSummary ? (
                <p className="font-sans text-sm text-bbm-sub">
                  {selectedSummary.summary}
                </p>
              ) : null}
            </div>
          )}

          {/* Playbooks index */}
          <div className="mt-10">
            <SectionTitle kicker="PLAYBOOKS" title="Response playbooks.">
              One playbook per threat, straight from the backend.
            </SectionTitle>
            {playbooksLoading ? (
              <Loading label="LOADING PLAYBOOKS…" />
            ) : playbooksError ? (
              <ErrorBox message={playbooksError} onRetry={loadPlaybooks} />
            ) : playbooks.length === 0 ? (
              <p className="font-sans text-sm text-bbm-sub">No playbooks published yet.</p>
            ) : (
              <div className="border border-bbm-border divide-y divide-bbm-border">
                {playbooks.map((p) => (
                  <button
                    key={p.threat_id}
                    type="button"
                    data-testid={`uniforce-playbook-${p.threat_id}`}
                    onClick={() => selectThreat(p.threat_id)}
                    className="w-full text-left px-5 py-4 hover:bg-bbm-surface transition-colors"
                  >
                    <div className="font-mono text-[11px] tracking-meta text-bbm-text">{p.title}</div>
                    <div className="font-sans text-xs text-bbm-sub mt-1">
                      {p.steps?.length || 0} steps · open the threat to read it
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right column: operator token, signal check, posture */}
        <div className="col-span-12 lg:col-span-5 space-y-10">
          {/* Operator token */}
          <div className="border border-bbm-border bg-bbm-surface p-6">
            <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">
              OPERATOR SIGN-IN
            </div>
            <label className="block">
              <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-2">
                OPERATOR TOKEN
              </div>
              <input
                type="password"
                data-testid="uniforce-token"
                value={token}
                onChange={(e) => setToken(e.target.value)}
                placeholder="Paste the operator token"
                autoComplete="off"
                className={baseInput}
              />
            </label>
            <p className="font-sans text-xs text-bbm-sub mt-3 leading-relaxed">
              Held in memory only for this page — never stored, never sent anywhere except the
              backend with a write action. Reads work without it; checking a signal and changing
              the checklist need it.
            </p>
          </div>

          {/* Check a signal */}
          <div>
            <SectionTitle kicker="SIGNAL CHECK" title="Check a signal.">
              Describe what you saw and tick the indicators that match. The backend matches it
              against the threat library and records the governance decision.
            </SectionTitle>
            <form
              onSubmit={submitSignal}
              data-testid="uniforce-signal-form"
              className="border border-bbm-border bg-bbm-bg p-6 md:p-8 space-y-6"
            >
              <label className="block">
                <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-2">
                  SIGNAL TYPE
                </div>
                <input
                  data-testid="uniforce-signal-type"
                  value={signalType}
                  onChange={(e) => setSignalType(e.target.value)}
                  placeholder="e.g. Suspicious invoice email"
                  className={baseInput}
                />
              </label>
              <label className="block">
                <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-2">
                  DESCRIPTION
                </div>
                <textarea
                  data-testid="uniforce-signal-description"
                  rows={3}
                  value={signalDesc}
                  onChange={(e) => setSignalDesc(e.target.value)}
                  placeholder="What happened, in plain words — who received it, what it asked for."
                  className={`${baseInput} resize-none`}
                />
              </label>
              <label className="block">
                <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-2">SITE</div>
                <input
                  data-testid="uniforce-signal-site"
                  value={signalSite}
                  onChange={(e) => setSignalSite(e.target.value)}
                  className={baseInput}
                />
              </label>

              <div>
                <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-3">
                  INDICATORS THAT MATCH
                </div>
                {threats.length === 0 ? (
                  <p className="font-sans text-xs text-bbm-sub">
                    Indicators appear once the threat library loads.
                  </p>
                ) : (
                  <div className="space-y-4 max-h-72 overflow-y-auto pr-1">
                    {threats.map((t) => {
                      const inds = details[t.id]?.indicators || [];
                      return (
                        <div key={t.id}>
                          <div className="font-mono text-[10px] tracking-meta text-bbm-text">
                            {t.name}
                          </div>
                          {inds.length === 0 ? (
                            <div className="font-sans text-xs text-bbm-sub mt-1">
                              Indicators still loading…
                            </div>
                          ) : (
                            <div className="mt-2 space-y-2">
                              {inds.map((ind) => (
                                <label
                                  key={ind.id}
                                  className="flex items-start gap-3 cursor-pointer"
                                >
                                  <input
                                    type="checkbox"
                                    data-testid={`uniforce-indicator-${ind.id}`}
                                    checked={checkedIndicators.includes(ind.id)}
                                    onChange={() => toggleIndicator(ind.id)}
                                    className="mt-1 accent-[#C9A227]"
                                  />
                                  <span className="font-sans text-sm text-bbm-text leading-relaxed">
                                    {ind.label}
                                    <span className="font-mono text-[10px] text-bbm-brass ml-2">
                                      W{ind.weight}
                                    </span>
                                  </span>
                                </label>
                              ))}
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>

              {evalError && (
                <div className="border border-red-400/50 bg-red-400/5 p-4">
                  <p className="font-sans text-sm text-bbm-text leading-relaxed">{evalError}</p>
                </div>
              )}

              <button
                type="submit"
                disabled={evaluating}
                data-testid="uniforce-signal-submit"
                className="inline-flex items-center justify-center gap-3 px-8 h-12 border border-bbm-accent text-bbm-accent font-mono text-[11px] tracking-meta hover:bg-bbm-accent hover:text-black disabled:opacity-40 transition-colors"
              >
                <span className="w-1.5 h-1.5 rounded-full bg-bbm-accent bbm-pulse" />
                {evaluating ? "CHECKING…" : "CHECK SIGNAL ▸"}
              </button>
            </form>

            {evalResult && (
              <div className="mt-6 border border-bbm-accent bg-bbm-surface p-6" data-testid="uniforce-eval-result">
                <div className="font-mono text-[10px] tracking-meta text-bbm-accent mb-3">
                  EVALUATION RESULT
                </div>
                <h3 className="font-serif text-2xl text-bbm-text">{evalResult.threat_name}</h3>
                <div className="mt-4 flex flex-wrap gap-3">
                  <span className="font-mono text-[11px] tracking-meta px-3 py-1.5 border border-bbm-border text-bbm-text">
                    RISK SCORE · {evalResult.risk_score}
                  </span>
                  <span
                    className={`font-mono text-[11px] tracking-meta px-3 py-1.5 border border-bbm-border ${
                      RISK_STYLE[evalResult.risk_level] || "text-bbm-text"
                    }`}
                  >
                    RISK LEVEL · {evalResult.risk_level}
                  </span>
                </div>
                {evalResult.explanation && (
                  <p className="font-sans text-sm text-bbm-sub mt-4 leading-relaxed">
                    {evalResult.explanation}
                  </p>
                )}
                {evalResult.recommended_actions?.length > 0 && (
                  <>
                    <div className="font-mono text-[10px] tracking-meta text-bbm-brass mt-6 mb-2">
                      RECOMMENDED ACTIONS
                    </div>
                    <ul className="font-sans text-sm text-bbm-text space-y-2 leading-relaxed">
                      {evalResult.recommended_actions.map((a, i) => (
                        <li key={i}>· {a}</li>
                      ))}
                    </ul>
                  </>
                )}
                <div className="bbm-rule my-6" />
                <div className="font-mono text-xs grid grid-cols-3 gap-y-3 gap-x-4 text-bbm-text">
                  <div className="text-bbm-brass tracking-meta text-[10px]">DECISION</div>
                  <div className="col-span-2">{evalResult.decision}</div>
                  <div className="text-bbm-brass tracking-meta text-[10px]">DECIDING LOCK</div>
                  <div className="col-span-2">{evalResult.deciding_lock}</div>
                  <div className="text-bbm-brass tracking-meta text-[10px]">DECISION RECORD</div>
                  <div className="col-span-2 break-all">{evalResult.decision_record_id}</div>
                </div>
              </div>
            )}
          </div>

          {/* Defence posture */}
          <div>
            <SectionTitle kicker="DEFENCE POSTURE" title="Defence posture.">
              The checklist for a site, scored from the backend. Tick items off as they are done —
              each change is saved to the backend and needs the operator token.
            </SectionTitle>
            <div className="border border-bbm-border bg-bbm-bg p-6 md:p-8">
              <div className="flex gap-3 items-end">
                <label className="block flex-1">
                  <div className="font-mono text-[10px] tracking-meta text-bbm-brass mb-2">SITE</div>
                  <input
                    data-testid="uniforce-posture-site"
                    value={postureSite}
                    onChange={(e) => setPostureSite(e.target.value)}
                    className={baseInput}
                  />
                </label>
                <button
                  type="button"
                  data-testid="uniforce-posture-load"
                  onClick={() => loadPosture(postureSite)}
                  disabled={postureLoading}
                  className="shrink-0 px-5 h-10 border border-bbm-accent text-bbm-accent font-mono text-[11px] tracking-meta hover:bg-bbm-accent hover:text-black disabled:opacity-40 transition-colors"
                >
                  {postureLoading ? "LOADING…" : "LOAD"}
                </button>
              </div>

              <div className="mt-6">
                {postureLoading ? (
                  <Loading label="LOADING POSTURE…" />
                ) : postureError ? (
                  <ErrorBox message={postureError} onRetry={() => loadPosture(postureSite)} />
                ) : posture ? (
                  <>
                    <div className="flex flex-wrap items-baseline gap-4">
                      <span className="font-serif text-5xl text-bbm-text">{posture.score}</span>
                      <span className="font-mono text-[11px] tracking-meta text-bbm-sub">
                        POSTURE SCORE · {posture.completed} OF {posture.total} DONE
                      </span>
                    </div>
                    <div className="h-1.5 bg-bbm-border mt-4">
                      <div
                        className="h-full bg-bbm-accent transition-all"
                        style={{
                          width: `${posture.total ? (posture.completed / posture.total) * 100 : 0}%`,
                        }}
                      />
                    </div>
                    <div className="mt-6 space-y-3">
                      {posture.checklist.map((item) => (
                        <label
                          key={item.id}
                          className="flex items-start gap-3 cursor-pointer border border-bbm-border p-4 hover:border-bbm-borderHi transition-colors"
                        >
                          <input
                            type="checkbox"
                            data-testid={`uniforce-checklist-${item.id}`}
                            checked={!!item.done}
                            disabled={postureSaving === item.id}
                            onChange={(e) => toggleChecklist(item.id, e.target.checked)}
                            className="mt-1 accent-[#C9A227]"
                          />
                          <span className="flex-1 font-sans text-sm text-bbm-text leading-relaxed">
                            {item.label}
                            {postureSaving === item.id && (
                              <span className="font-mono text-[10px] text-bbm-brass ml-2">
                                SAVING…
                              </span>
                            )}
                          </span>
                          <span className="font-mono text-[10px] text-bbm-brass whitespace-nowrap">
                            W{item.weight}
                          </span>
                        </label>
                      ))}
                    </div>
                    {!token && (
                      <p className="font-sans text-xs text-bbm-sub mt-4 leading-relaxed">
                        Changing the checklist needs the operator token above.
                      </p>
                    )}
                  </>
                ) : null}
              </div>
            </div>
          </div>
        </div>
      </section>

      {proposed && (
        <div className="sr-only" data-testid="uniforce-proposed-first">
          {proposed.id}
        </div>
      )}
    </div>
  );
};

export default UniForce;
