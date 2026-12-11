"""Domain engine for Form Without Function (formfill)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from evidence_store import EvidenceStore, SourceRecord, TenantIsolationError
from neurosymbolic import (
    GateDecision,
    GateInput,
    KGNode,
    KnowledgeHyperGraph,
    QualifiedRelation,
    WorkflowDAG,
    check_required_event,
    draft_gate,
    sanitize_untrusted_text,
)
from ontology_io import export_jsonld, validate_graph_shapes

SKILL_NAME = 'Form Without Function'
SKILL_SLUG = 'form-without-function'
ALIAS = 'formfill'
VERSION = "0.1.0"
QUIP = 'Turning three EHR tabs and a sigh into an unsigned, receipt-backed draft form.'


def run_workflow(
    data: Dict[str, Any],
    subcommand: str = 'list',
    dry_run: bool = False,
    config: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    tenant_id = str(data.get("tenant_id") or (config or {}).get("tenant_id") or "")
    subject_id = str(data.get("subject_id") or "")
    policy_version = data.get("policy_version")
    feed_current = bool(data.get("feed_current", False))
    scope_complete = bool(data.get("scope_complete", False))

    if not tenant_id:
        raise TenantIsolationError("Missing tenant_id; cross-tenant guard blocked execution.")

    store = EvidenceStore(tenant_id=tenant_id)
    graph = KnowledgeHyperGraph(tenant_id=tenant_id)
    dag = WorkflowDAG()

    tpl = data.get("template", {})
    records = data.get("records", [])
    merged_data = {"subject_id": subject_id}
    for idx, r in enumerate(records):
        rec = SourceRecord(tenant_id=tenant_id, subject_id=subject_id, record_id=r["id"], record_type="Encounter", version=r.get("version", "1"), effective_at=r.get("effective_at", "2026-12-01T00:00:00Z"), recorded_at=r.get("effective_at", "2026-12-01T00:00:00Z"), payload=r.get("data", {}))
        store.add_record(rec)
        for k, v in r.get("data", {}).items():
            merged_data[k] = (sanitize_untrusted_text(str(v)), rec.record_id)

    findings = []
    missing_non_cert = False
    for f in tpl.get("fields", []):
        fid = f["id"]
        graph.add_node(KGNode(fid, "FormField", f.get("label", fid), {"requires_certification": bool(f.get("requires_certification"))}))
        if f.get("requires_certification"):
            findings.append({"kind": "certification_locked", "status": "unknown", "item": fid, "detail": f"{f.get('label', fid)} locked by Signature Wall; clinician attestation required.", "owner": "ordering-clinician"})
            continue
        sk = f.get("source_key")
        if sk == "subject_id":
            findings.append({"kind": "populated_field", "status": "observed", "item": fid, "detail": f"{f.get('label', fid)} = {subject_id} (verified subject context)", "owner": "draft"})
        elif sk and sk in merged_data:
            val, rid = merged_data[sk]
            graph.add_hyperedge(QualifiedRelation(f"bind-{fid}", "FieldEvidenceBinding", {"field": fid, "record": rid, "template": tpl.get("id", "tpl")}, (rid,), "form-draft", str(policy_version or "v1"), "observed"))
            findings.append({"kind": "populated_field", "status": "observed", "item": fid, "detail": f"{f.get('label', fid)} = {val} [source: {rid}]", "owner": "draft"})
        else:
            missing_non_cert = True
            findings.append({"kind": "missing_evidence", "status": "unknown" if not scope_complete else "not_observed", "item": fid, "detail": f"{f.get('label', fid)} left blank (missing authorized evidence).", "owner": "clinician-review"})

    decision = draft_gate(GateInput(
        tenant_matches=True,
        subject_verified=bool(subject_id),
        authorized=True,
        source_current=feed_current,
        evidence_complete=scope_complete and not missing_non_cert,
        conflict_present=False,
        policy_version_known=bool(policy_version),
    ))

    repo_root = Path(__file__).resolve().parents[3]
    ctx_path = repo_root / "ontology" / "context.jsonld"
    if not ctx_path.exists():
        ctx_path = Path(__file__).resolve().parents[1] / "assets" / "context.jsonld"
    jsonld = export_jsonld(graph, ctx_path)
    shape_errors = validate_graph_shapes(jsonld)
    if shape_errors:
        decision = GateDecision.REVIEW

    return {
        "skill": SKILL_NAME,
        "slug": SKILL_SLUG,
        "alias": ALIAS,
        "version": VERSION,
        "subcommand": subcommand,
        "dry_run": dry_run,
        "tenant_id": tenant_id,
        "subject_id": subject_id,
        "decision": decision.value,
        "feed_current": feed_current,
        "scope_complete": scope_complete,
        "findings": findings,
        "shape_errors": shape_errors,
        "record_count": len(store.all_records()),
        "node_count": len(graph.nodes),
        "hyperedge_count": len(graph.hyperedges),
        "jsonld": jsonld,
    }
