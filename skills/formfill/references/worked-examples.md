# Worked Examples — Form Without Function (`/formfill`)

## Example 1: Primary synthetic workflow (`attendance_missing_cert.json`)

```bash
python skills/formfill/scripts/formfill.py list --fixture fixtures/attendance_missing_cert.json --verbose
```

- Verifies tenant isolation and SHA-256 source record provenance.
- Builds typed KG nodes and role-labelled `QualifiedRelation` hyperedges.
- Returns explicit gate status (`draft` or `review`) with owner accountability.

## Example 2: JSON-LD dry-run export

```bash
python skills/formfill/scripts/formfill.py validate --fixture fixtures/attendance_valid.json --format jsonld --dry-run
```

- Emits local-context JSON-LD 1.1 (`@context` + `@graph`) validated against `ontology/shapes.ttl`.
