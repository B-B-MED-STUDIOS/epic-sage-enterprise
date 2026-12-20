# M.E.D Sovereign Specification — Document Pipeline

**BUILT BY M.E.D Studios**

Automated document generation pipeline for all sovereign-grade specification documents.

---

## Documents

| File | Description |
|------|-------------|
| `Annex-A-Volume-1.docx` | System Blueprint & Architecture |
| `Annex-B-Volume-2.docx` | Governance and Oversight Framework |
| `MED-Operator-CLI-Sovereign-Spec.docx` | Operator CLI Sovereign Core Specification |

---

## Local Build (requires Pandoc)

```bash
# Install Pandoc (macOS)
brew install pandoc

# Build all documents
make all

# Build individual documents
make annex-a
make annex-b
make cli-spec
```

---

## CI/CD Pipeline

Every push to `main` that touches `docs/spec-pipeline/**` (and pull requests
touching the same paths) automatically generates all three `.docx` documents
and uploads them as GitHub Actions artifacts (retained 90 days).

**Artifacts:** GitHub → Actions → Latest run → Artifacts → `med-sovereign-specs-<sha>`

---

## Structure

```
.
├── docs/
│   ├── annex-a-volume-1.md          # Annex A source
│   ├── annex-b-volume-2.md          # Annex B source
│   └── med-operator-cli-spec.md     # CLI spec source
├── output/                          # Generated .docx files (gitignored)
├── .github/workflows/spec-docs.yml  # CI/CD pipeline (path-limited to docs/spec-pipeline/**)
├── Makefile                         # Local build commands
└── README.md
```

---

*Built By M.E.D Studios — Sovereign-grade systems, sovereign-grade documentation.*
