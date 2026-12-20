"""Doctrine reference data — the consolidated 85-position register (§21)
and the MD-00 annex hierarchy (§7).

Source: UNI-Locked Consolidated Portfolio Doctrine, 20 December 2026.
This is reference data, versioned with the code: it is the doctrine's
record, not operational state, so it lives in code (not the database) and is
served read-only. Maturity levels are Doctrine §19's nine levels, assigned
conservatively — "Prototype" only where a working implementation exists in
this repository or the recorded project record evidences it; everything else
stays at Concept / Specification developed. Nothing here upgrades an asset's
status without evidence.

Positions 23, 24, 29, 30 and 36 carry the locked deployment terms
(1 UNI-SPHERE + 10 hand units per LGA).
"""

# (number, family, asset, maturity, notes)
POSITIONS: list[tuple[int, str, str, str, str]] = [
    (1, "Corporate", "BBMEDS", "Production", "Registered business name (ABN 32 328 806 584), operating."),
    (2, "Doctrine", "MD-00", "Doctrine established", "Root governing instrument."),
    (3, "Intelligence", "EPIC", "Prototype", "Working implementation in this backend."),
    (4, "Operating system", "EPIC.OS", "Prototype", "Working implementation in this backend."),
    (5, "Governance", "S.A.G.E.", "Prototype", "Working implementation in this backend."),
    (6, "Continuity", "BOB", "Prototype", "Prototype v0.2.0, stub replies only (Doctrine §10)."),
    (7, "Intelligence architecture", "INI", "Prototype", "Enforced by the S.A.G.E. rules engine in this build."),
    (8, "Intelligence architecture", "IAI", "Prototype", "Enforced by the S.A.G.E. rules engine in this build."),
    (9, "Intelligence architecture", "IOI", "Prototype", "Enforced by the S.A.G.E. rules engine in this build."),
    (10, "Intelligence architecture", "AIA", "Prototype", "Enforced by the S.A.G.E. rules engine in this build."),
    (11, "Geospatial", "WORLDVIEW", "Prototype", "Working implementation in this backend; demonstrator."),
    (12, "Infrastructure", "National Flow Graph", "Prototype", "Working implementation in this backend."),
    (13, "Civic technology", "CivicLens", "Concept", "Civic/infrastructure intelligence concept."),
    (14, "Field acquisition", "Walk-to-Map", "Concept", "Field acquisition and micro-digital-twin intake."),
    (15, "Telecommunications", "OZ7", "Concept", "Architectural development programme, not a deployed network."),
    (16, "Sovereign ecosystem", "UNI-VERSE", "Concept", "Governed communications network, simulation stage."),
    (17, "Hardware architecture", "UNI-SPHERE", "Concept", "LGA custody and operations boundary. Locked: 1 per LGA."),
    (18, "Simulation", "UNI-Sphere Simulator", "Concept", "Simulator concept."),
    (19, "Endpoint OS", "UNI-OS", "Concept", "Endpoint operating system concept."),
    (20, "Device intelligence", "UNI-BOB", "Prototype", "BOB on the hand unit; prototype v0.2.0."),
    (21, "Robotics", "UNI-BALL", "Concept", "Embodied device concept — specification, not built hardware."),
    (22, "Robotics", "UNI-BALL XTRM", "Concept", "Embodied device concept — specification, not built hardware."),
    (23, "Hardware", "UNI hand unit", "Concept", "Locked deployment: 10 hand units per LGA."),
    (24, "Hardware", "UNI hand unit /027 concept", "Concept", "Locked deployment: 10 hand units per LGA."),
    (25, "Hardware", "UNI Tablet", "Concept", "Tablet concept."),
    (26, "Cloud", "UNI-CLOUD", "Concept", "Cloud concept."),
    (27, "Security", "UNI-SHIELD", "Concept", "Security concept."),
    (28, "Infrastructure", "UNI-CORE", "Concept", "Infrastructure concept."),
    (29, "Architecture", "UNI federation", "Concept", "Governed inter-SPHERE activity. Locked deployment: 1 UNI-SPHERE + 10 hand units per LGA."),
    (30, "Integration", "UNI-SPHERE integration", "Concept", "Locked deployment: 1 UNI-SPHERE + 10 hand units per LGA."),
    (31, "Engineering", "UNI-FORGE", "Concept", "Engineering concept."),
    (32, "Operations", "UNI-FLOW", "Concept", "Workflow orchestration; founder-named line, detail incomplete."),
    (33, "Data", "UNI-DATA", "Concept", "Data layer concept."),
    (34, "Identity", "UNI Device Pledge Portal (specified interface)", "Concept", "Specified interface only. A live pledge instrument is quarantined as unverified (§20)."),
    (35, "Identity hardware", "USB-C Token", "Concept", "Token hardware cost and certification TBD (blocker R8)."),
    (36, "Endpoint", "Hand unit endpoint (locked allocation: 10 per LGA)", "Concept", "Locked deployment: 10 hand units per LGA."),
    (37, "Connectivity", "EPIC Intelligence Tunnel", "Concept", "Secure intelligence transport concept."),
    (38, "Operations", "EPIC Console", "Demonstrator", "Documented demonstrator (Next.js 14, v0.3/v0.4)."),
    (39, "Governance", "AuthorityTokens", "Specification developed", "Design recorded in Doctrine §9."),
    (40, "Privacy", "Sovereign Privacy Boundary", "Specification developed", "Design recorded in Doctrine §9."),
    (41, "Privacy", "PrivacyBoundaryDescriptor", "Specification developed", "Design recorded in Doctrine §9."),
    (42, "Identity", "SovereignIdentity", "Specification developed", "Design recorded in Doctrine §9."),
    (43, "Continuity", "BOB Cloud", "Concept", "Specified architecture (§10)."),
    (44, "Identity", "BOB Identity Bible", "Prototype", "Single-page app in the BOB-Identity-Bible repo."),
    (45, "Lineage", "LineageChain", "Specification developed", "Design recorded in Doctrine §9."),
    (46, "Audit", "AuditLedger", "Prototype", "Implemented as the hash-chained decision/audit tables in this backend."),
    (47, "Governance", "EthicsEngine", "Specification developed", "Governance component recorded in Doctrine §9."),
    (48, "Security", "ImmutableLogicGuard", "Specification developed", "Governance component recorded in Doctrine §9."),
    (49, "Governance", "OverrideEngine", "Specification developed", "Governance component recorded in Doctrine §9."),
    (50, "Compliance", "ComplianceScheduler", "Specification developed", "Governance component recorded in Doctrine §9."),
    (51, "Accommodation", "ECL", "Concept", "Accommodation governance line (AGE domain)."),
    (52, "Accommodation", "Emergency Accommodation Continuity System", "Concept", "AGE domain."),
    (53, "Housing", "Housing and tenancy workflows", "Concept", "AGE domain."),
    (54, "Property", "Real estate documentation tooling", "Concept", "Operations tooling."),
    (55, "Resilience", "STR Framework", "Specification developed", "Stability, Tenancy and Resilience framework."),
    (56, "Operations", "SPMD", "Concept", "Separately tracked workstream; legacy material archived as X-02."),
    (57, "Robotics", "Robotics Doctrine", "Specification developed", "B-03 operational procedures."),
    (58, "Creative", "HALO HOUSE", "Concept", "Creative layer — separate from the Sovereign Core."),
    (59, "Cultural technology", "VELVET", "Concept", "Creative layer — separate from the Sovereign Core."),
    (60, "Applications", "Perfect Drag Queen App", "Concept", "Creative layer — separate from the Sovereign Core."),
    (61, "Documents", "Document automation", "Prototype", "Practical operations tooling recorded in Doctrine §15."),
    (62, "Documents", "PDF tooling", "Prototype", "Practical operations tooling recorded in Doctrine §15."),
    (63, "Finance", "Bank invoice matching", "Prototype", "Practical operations tooling recorded in Doctrine §15."),
    (64, "Finance", "Landlord deposit tracking", "Prototype", "Practical operations tooling recorded in Doctrine §15."),
    (65, "Hardware research", "Bauhn ADMSW-0424-R", "Research", "Retained as research, not a BBMEDS product."),
    (66, "Automation", "Timer systems", "Concept", "Operations automation."),
    (67, "Legal", "NDA handling", "Concept", "Operations automation."),
    (68, "Engineering", "GitHub automation", "Concept", "Operations automation."),
    (69, "Engineering", "Delivery pipelines", "Concept", "Operations automation."),
    (70, "Digital delivery", "Landing-page generation", "Concept", "Operations automation."),
    (71, "Digital delivery", "Share cards", "Concept", "Operations automation."),
    (72, "Digital delivery", "Open Graph assets", "Concept", "Operations automation."),
    (73, "AI development", "AI-assisted development", "Concept", "Operations automation."),
    (74, "Automation", "Autonomous AI business experiments", "Concept", "Segregated experimental boundary (§15)."),
    (75, "Automation", "Low-budget agentic systems", "Concept", "Segregated experimental boundary (§15)."),
    (76, "Compliance", "D-01 Sovereignty Framework", "Specification developed", "Five-tier data classification, Public to Top Secret."),
    (77, "Architecture", "A-Series", "Specification developed", "A-01 EPIC, A-02 S.A.G.E., A-03 WORLDVIEW, A-04 EPIC.OS, A-05 National Flow Graph."),
    (78, "Operations", "B-Series", "Specification developed", "B-01 EPIC, B-02 S.A.G.E., B-03 Robotics procedures."),
    (79, "Engineering", "C-Series", "Specification developed", "C-01 EPIC, C-02 EPIC.OS technical specifications."),
    (80, "Compliance", "D-Series", "Specification developed", "D-01 plus the D-Series Policy Quintet."),
    (81, "Deployment", "E-Series", "Concept", "Deployment series; no content recorded in the annex hierarchy."),
    (82, "Commercial", "F-Series", "Specification developed", "F-01 Master Licensing Agreement."),
    (83, "Strategy", "G-Series", "Specification developed", "G-01 National Strategic Planning Framework."),
    (84, "Legacy", "X-Series", "Specification developed", "X-01 STR Framework, X-02 SPMD — archived learning artefacts."),
    (85, "Commercial IP", "Product and deployment licensing estate", "Concept", "Licensing estate."),
]

# Annex hierarchy (Doctrine §7). Amendment funnel: Exploratory Annex ->
# Limited Pilot -> Impact Assessment -> S.A.G.E. Review -> EPIC Feasibility
# Check -> Master Doctrine Amendment.
ANNEXES: list[dict] = [
    {"series": "Root Doctrine", "codes": ["MD-00", "MI-00"],
     "scope": "Root governing identity, mission, non-negotiable principles, strict dependency graph."},
    {"series": "Architecture", "codes": ["A-01", "A-02", "A-03", "A-04", "A-05"],
     "scope": "Core platform blueprints: EPIC (A-01), S.A.G.E. (A-02), WORLDVIEW (A-03), EPIC.OS (A-04), National Flow Graph (A-05)."},
    {"series": "Operations", "codes": ["B-01", "B-02", "B-03"],
     "scope": "Operational procedures for EPIC (B-01), S.A.G.E. (B-02), Robotics Doctrine (B-03 — human supervisory control, Level 1-4 emergency response tiers). Note: B-02 title material still carries the retired housing expansion and must be corrected before external use."},
    {"series": "Engineering", "codes": ["C-01", "C-02"],
     "scope": "Technical contracts, JSON/gRPC schemas, security (TLS 1.3 / AES-256) and SLA targets for EPIC (C-01) and EPIC.OS (C-02)."},
    {"series": "Compliance", "codes": ["D-01", "D-02", "D-03", "D-04", "D-05", "D-06"],
     "scope": "Sovereignty Compliance Framework (D-01, five-tier data classification from Public to Top Secret) plus the D-Series Policy Quintet."},
    {"series": "Legal & Licensing", "codes": ["F-01"],
     "scope": "Master Licensing Agreement — perpetual IP retention with revocable, non-exclusive territorial rights and Sydney arbitration."},
    {"series": "Strategy", "codes": ["G-01"],
     "scope": "National Strategic Planning Framework — 15-year phased pathway: Foundation Y1-5, Regional Expansion Y3-10, National Integration Y7-15."},
    {"series": "Legacy Archive", "codes": ["X-01", "X-02"],
     "scope": "Historical artefacts (STR Framework X-01, SPMD X-02) preserved with explicit metadata as learning artefacts, never current authority."},
]


def get_position(number: int) -> dict | None:
    """Return one register position by number (1-85), or None."""
    for number_, family, asset, maturity, notes in POSITIONS:
        if number_ == number:
            return {
                "number": number_,
                "family": family,
                "asset": asset,
                "maturity": maturity,
                "notes": notes,
            }
    return None


def list_positions() -> list[dict]:
    """Return all 85 register positions in order."""
    return [
        {
            "number": number,
            "family": family,
            "asset": asset,
            "maturity": maturity,
            "notes": notes,
        }
        for number, family, asset, maturity, notes in POSITIONS
    ]


def positions_by_family(family: str) -> list[dict]:
    """Return positions in one family (case-insensitive match)."""
    wanted = family.strip().lower()
    return [p for p in list_positions() if p["family"].lower() == wanted]
