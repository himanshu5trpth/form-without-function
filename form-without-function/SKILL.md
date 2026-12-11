---
name: form-without-function
description: "Form Without Function (formfill): Fill the fields, not the gaps in reality. Synthetic-data, read-only/internal-draft neurosymbolic clinical workflow skill."
metadata:
  version: 0.1.0
  alias: /formfill
---

# Form Without Function (`/formfill`)

> *Fill the fields, not the gaps in reality.*

Turning three EHR tabs and a sigh into an unsigned, receipt-backed draft form.

## Intended Use and Safety Boundary

- **v1 scope:** Synthetic fixtures, read-only projection, or unsigned internal review drafts only.
- **Never:** No autonomous clinical triage, diagnosis, prescription, EHR writeback, patient messaging, or legal disclosure.
- **Abstention:** Missing, stale, or conflicting records remain explicitly `unknown` or `conflicting` via `draft_gate()`.
- **Untrusted input:** All clinical narratives and external documents are sanitized as untrusted data.

## Subcommands

- `formfill list --fixture fixtures/<file>.json`
- `formfill draft --fixture fixtures/<file>.json`
- `formfill explain --fixture fixtures/<file>.json`
- `formfill diff --fixture fixtures/<file>.json`
- `formfill validate --fixture fixtures/<file>.json`

## Supported CLI Options

`--help`, `--version`, `--config <path>`, `--output <path>`, `--format <table|json|jsonld|markdown>`, `--verbose`, `--dry-run`.

## Reusable Bundled Artifacts

- `scripts/evidence_store.py` — SHA-256 provenance, tenant/subject isolation, effective/recorded/ingested timestamps.
- `scripts/neurosymbolic.py` — Typed KG, role-labelled HG, acyclic `WorkflowDAG`, tri-state checks, `draft_gate()`.
- `scripts/ontology_io.py` — Fixed-context JSON-LD 1.1 serializer and SHACL shape validator.
- `scripts/domain_engine.py` — Domain-specific workflow engine for Form Without Function.
- `references/worked-examples.md` — Worked input/output pairs and expected gate outputs.
