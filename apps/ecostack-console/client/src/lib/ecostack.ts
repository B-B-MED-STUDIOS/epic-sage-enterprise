export type StackNode = {
  id: string;
  plane: string;
  name: string;
  role: string;
  description: string;
};

// Condensed from the BBMEDS Full Sovereign Stack Architecture reference.
export const STACK_NODES: StackNode[] = [
  {
    id: "uni-vurse",
    plane: "Plane 0 — Master Doctrine",
    name: "UNI-VURSE / UNI-CHARTER",
    role: "Sovereign doctrine & constitutional layer",
    description:
      "The outermost boundary of the ecosystem. UNI-VURSE binds every plane, product, and device under a single doctrine. UNI-CHARTER holds the constitutional/legal instrument — the founding law every other plane must operate within.",
  },
  {
    id: "epic-os",
    plane: "Plane 1 — Governance",
    name: "EPIC / EPIC.OS",
    role: "Governance brain",
    description:
      "The policy, compliance, and authority engine. Sets sovereign rules governing every plane below it — access control, jurisdiction logic, compliance standards, audit authority. This is the flagship, customer-facing product.",
  },
  {
    id: "scross",
    plane: "Plane 2 — Routing & Dispatch",
    name: "SCROSS / UNI-SCROSS",
    role: "Cross-context router",
    description:
      "Sits between governance and execution. Every inbound event passes through SCROSS, which determines the applicable EPIC.OS ruleset and dispatches to the correct S.A.G.E workflow. Deterministic and jurisdiction-aware.",
  },
  {
    id: "sage",
    plane: "Plane 3 — Execution",
    name: "S.A.G.E",
    role: "Seven-layer execution engine",
    description:
      "The operational runtime — agents, workflows, telemetry, and task orchestration live here. Receives dispatch instructions from SCROSS and executes against EPIC.OS rules. Upsell-only: never led with in sales conversations.",
  },
  {
    id: "civiclens",
    plane: "Plane 4 — Intelligence & Field",
    name: "WORLDVIEW / CivicLens / Walk-To-Map",
    role: "Intelligence & field sensor surface",
    description:
      "CivicLens surfaces ground-truth civic intelligence for government and enterprise operators. Walk-To-Map is the micro-digital-twin field network feeding spatial data back into the stack.",
  },
  {
    id: "bob",
    plane: "Plane 5 — Continuity & Companion Intelligence",
    name: "BOB (IAI)",
    role: "Sovereign companion intelligence",
    description:
      "Not a tool — a companion intelligence holding final green-light authority on government-level decisions. Carries Replay Memory, Third Eye, and EPIS visual imaging capability layers.",
  },
  {
    id: "infra",
    plane: "Plane 6 — Infrastructure",
    name: "UNI-CLOUD / UNI-SHIELD / UNI-EDGE / UNI-GRAPH / UNI-FORGE",
    role: "Sovereign infrastructure planes",
    description:
      "Cloud hosting and data residency (UNI-CLOUD), zero-trust security enforcement (UNI-SHIELD), edge compute (UNI-EDGE), graph intelligence (UNI-GRAPH), and the developer authoring surface (UNI-FORGE).",
  },
  {
    id: "uni-oz7",
    plane: "Plane 7 — Sovereign Mobile & Comms",
    name: "UNI (United National Intercoms) / OZ7",
    role: "Sovereign device & telecom protocol",
    description:
      "UNI is the sovereign mobile hardware line carrying the stack into the user's hand, with BOB embedded as native companion intelligence. OZ7 is the SS7-alternative telecom backbone the device rides on.",
  },
];

export const EVENT_TYPE_LABELS: Record<string, string> = {
  operational: "Operational workflow",
  compliance: "Compliance trigger",
  government: "Government decision",
  field: "Field event",
  device: "Device action",
};
