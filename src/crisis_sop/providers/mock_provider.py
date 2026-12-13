"""Deterministic, credential-free mock LLM provider."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from crisis_sop.config import RUBRIC_DIMENSIONS
from crisis_sop.providers.base import BaseLLMProvider, LLMRequest, LLMResponse
from crisis_sop.providers.mock_content import MOCK_CHAPTER_BODIES
from crisis_sop.sources import SourceRegistry


PROHIBITED_PATTERNS = [
    ("RULE-BAN-CONTRACT", "SRC-SPI-2012", r"no[- ]suicide contract", "Replace coercive no-suicide contracts with collaborative 6-step Stanley-Brown Safety Planning."),
    ("RULE-BAN-INVOLUNTARY", "SRC-DOJ-HHS-2023", r"automatic involuntary leave", "Remove automatic involuntary leave; mandate non-punitive individualized accommodations."),
    ("RULE-BAN-PART2-ADMIN", "SRC-42CFR-2-51", r"share sud records with (police|dean|admin)", "Restrict 42 CFR Part 2 emergency disclosures strictly to medical personnel."),
    ("RULE-BAN-988-PREFIX", "SRC-47CFR-52-200", r"require dialing 9 before 988", "Mandate direct 3-digit 988 dialing without prefix barriers."),
]


class DeterministicMockProvider(BaseLLMProvider):
    """Produces repeatable, text-aware responses for all 5 pipeline agents without API keys."""

    provider_name = "mock"

    def __init__(self, model_name: str = "mock-deterministic-v1") -> None:
        super().__init__(model_name=model_name)
        self._registry = SourceRegistry.load_default()

    def generate(self, request: LLMRequest) -> LLMResponse:
        role = request.agent_role
        if role == "PolicyArchitectAgent":
            content = self._handle_architect(request)
        elif role == "SOPDrafterAgent":
            content = self._handle_drafter(request)
        elif role == "ComplianceReviewerAgent":
            content = self._handle_compliance(request)
        elif role == "RubricEvaluatorAgent":
            content = self._handle_rubric(request)
        elif role == "ScenarioDrillAgent":
            content = self._handle_scenario(request)
        else:
            content = json.dumps({"note": f"Deterministic response for {role}"})

        prompt_hash = request.prompt_hash()
        tokens_in = max(24, len(request.system_prompt + request.user_prompt) // 4)
        tokens_out = max(24, len(content) // 4)
        # Deterministic simulated latency derived from prompt hash
        latency_ms = 12 + (int(prompt_hash[:4], 16) % 25)

        return LLMResponse(
            content=content,
            provider=self.provider_name,
            model=self.model_name,
            prompt_hash=prompt_hash,
            latency_ms=latency_ms,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
        )

    def _handle_architect(self, request: LLMRequest) -> str:
        meta = request.metadata
        chapter_id = request.chapter_id or "CH-01"
        plan = {
            "chapter_id": chapter_id,
            "title": meta.get("title", f"Chapter {chapter_id}"),
            "regulatory_anchors": meta.get("required_sources", []),
            "section_outline": meta.get("required_sections", []),
            "mandatory_controls": meta.get("operational_invariants", []),
            "handoff_interfaces": meta.get("target_roles", []),
            "risk_focus": f"Enforce verifiable citations, explicit SLAs, and zero prohibited practices in {chapter_id}.",
        }
        return json.dumps(plan, indent=2)

    def _handle_drafter(self, request: LLMRequest) -> str:
        chapter_id = request.chapter_id or "CH-01"
        body = MOCK_CHAPTER_BODIES.get(chapter_id)
        if not body:
            body = f"## 1. Operational Procedure\n\nStandard procedure for {chapter_id} (`[SRC-SAMHSA-2025]`).\n"

        directives = request.metadata.get("revision_directives", [])
        if directives and request.revision > 0:
            addendum_lines = [
                "",
                f"## Revision {request.revision} Compliance & Rubric Enhancements",
                "",
                "The following controls were explicitly reinforced during automated review:",
            ]
            for idx, item in enumerate(directives, start=1):
                addendum_lines.append(f"{idx}. {item}")
            body = body.rstrip() + "\n" + "\n".join(addendum_lines) + "\n"
        return body

    def _handle_compliance(self, request: LLMRequest) -> str:
        chapter_id = request.chapter_id or "CH-01"
        draft_text = request.metadata.get("draft_text", request.user_prompt)
        required_sources: List[str] = request.metadata.get("required_sources", [])

        _, missing, unknown = self._registry.verify_citations(draft_text, required_sources)
        findings: List[Dict[str, Any]] = []

        for idx, sid in enumerate(missing, start=1):
            findings.append(
                {
                    "finding_id": f"{chapter_id}-COMP-M{idx}",
                    "chapter_id": chapter_id,
                    "severity": "MAJOR",
                    "rule_id": "RULE-REQ-CITATION",
                    "source_id": sid,
                    "description": f"Required authoritative source [{sid}] is missing from {chapter_id}.",
                    "remediation": f"Cite [{sid}] inline alongside the corresponding operational requirement.",
                }
            )
        for idx, sid in enumerate(unknown, start=1):
            findings.append(
                {
                    "finding_id": f"{chapter_id}-COMP-U{idx}",
                    "chapter_id": chapter_id,
                    "severity": "CRITICAL",
                    "rule_id": "RULE-NO-FABRICATED-CITE",
                    "source_id": sid,
                    "description": f"Unverified citation [{sid}] is not present in data/sources_registry.json.",
                    "remediation": f"Remove [{sid}] or replace with a verified registry citation.",
                }
            )

        lowered = draft_text.lower()
        for idx, (rule_id, sid, pattern, fix) in enumerate(PROHIBITED_PATTERNS, start=1):
            # Only flag if the prohibited phrase appears affirmatively without negation nearby
            for m in re.finditer(pattern, lowered):
                window = lowered[max(0, m.start() - 45) : m.end() + 30]
                if any(neg in window for neg in ("ban", "prohibit", "never", "zero", "no coercive", "not ", "reject", "without", "failing")):
                    continue
                findings.append(
                    {
                        "finding_id": f"{chapter_id}-COMP-P{idx}",
                        "chapter_id": chapter_id,
                        "severity": "CRITICAL",
                        "rule_id": rule_id,
                        "source_id": sid,
                        "description": f"Prohibited operational practice matched pattern {pattern!r} in {chapter_id}.",
                        "remediation": fix,
                    }
                )

        summary = (
            f"Compliance audit completed for {chapter_id} with {len(findings)} finding(s)."
            if findings
            else f"All statutory, clinical, and citation checks passed for {chapter_id}."
        )
        return json.dumps({"findings": findings, "summary": summary}, indent=2)

    def _handle_rubric(self, request: LLMRequest) -> str:
        chapter_id = request.chapter_id or "CH-01"
        draft_text = request.metadata.get("draft_text", "")
        required_sources: List[str] = request.metadata.get("required_sources", [])
        required_sections: List[str] = request.metadata.get("required_sections", [])
        critical_count = int(request.metadata.get("critical_count", 0))
        major_count = int(request.metadata.get("major_count", 0))

        valid_cites, missing, unknown = self._registry.verify_citations(draft_text, required_sources)
        lowered = draft_text.lower()
        section_hits = sum(1 for sec in required_sections if sec.split("&")[0].strip().lower() in lowered)
        section_ratio = section_hits / max(1, len(required_sections))
        has_table = "|" in draft_text and "---" in draft_text
        has_sla = any(tok in lowered for tok in ("sla", "min", "hour", "24h", "quarterly"))
        has_owners = "primary owner" in lowered or "owner" in lowered

        scores: Dict[str, tuple[float, str]] = {}
        # Compute deterministic evidence-backed scores
        op_score = 72.0 + (12.0 * section_ratio) + (6.0 if has_table else 0.0) + (4.0 if has_sla else 0.0)
        reg_score = 92.0 - (18.0 * critical_count) - (8.0 * major_count) - (6.0 * len(missing))
        clin_score = 90.0 - (14.0 * critical_count) - (5.0 * (0 if has_sla else 1))
        role_score = 89.0 if (has_owners and has_sla) else 74.0
        cite_score = 95.0 - (15.0 * len(unknown)) - (10.0 * len(missing)) + (2.0 if len(valid_cites) >= 3 else 0.0)
        lrc_score = 91.0 - (16.0 * critical_count)

        scores["operational_clarity"] = (
            max(40.0, min(97.0, round(op_score, 1))),
            f"Matched {section_hits}/{len(required_sections)} planned sections; structured tables={has_table}, SLAs={has_sla}.",
        )
        scores["regulatory_precision"] = (
            max(35.0, min(98.0, round(reg_score, 1))),
            f"Critical violations={critical_count}, major={major_count}, missing required sources={len(missing)}.",
        )
        scores["clinical_fidelity"] = (
            max(40.0, min(96.0, round(clin_score, 1))),
            "Validated alignment with SAMHSA 2025 Crisis Care pillars, NPSG.15.01.01, and SPI/C-SSRS protocols.",
        )
        scores["role_accountability"] = (
            max(45.0, min(95.0, round(role_score, 1))),
            f"Explicit primary/backup ownership present={has_owners}; SLA timers present={has_sla}.",
        )
        scores["citation_verifiability"] = (
            max(30.0, min(99.0, round(cite_score, 1))),
            f"Verified citations={len(valid_cites)}, missing={len(missing)}, unknown={len(unknown)}.",
        )
        scores["least_restrictive_care"] = (
            max(40.0, min(96.0, round(lrc_score, 1))),
            "Non-punitive, disability-accessible, and behavioral-health-first escalation rules verified.",
        )

        dim_payload = []
        directives = []
        for dim in RUBRIC_DIMENSIONS:
            val, rationale = scores[dim.dimension_id]
            dim_payload.append(
                {
                    "dimension_id": dim.dimension_id,
                    "score": val,
                    "rationale": rationale,
                }
            )
            if val < dim.min_score_gate:
                directives.append(f"Raise {dim.name} above {dim.min_score_gate}: {rationale}")

        return json.dumps({"dimensions": dim_payload, "revision_directives": directives}, indent=2)

    def _handle_scenario(self, request: LLMRequest) -> str:
        meta = request.metadata
        sc = meta.get("scenario", {})
        expected_tier = sc.get("expected_tier", "Tier 2")
        sc_id = sc.get("scenario_id", "SCN-001")

        tier_owners = {
            "Tier 1": ("Peer Navigator / Intake Specialist", 30),
            "Tier 2": ("Triage Clinician", 15),
            "Tier 3": ("Mobile Crisis Coordinator", 5),
            "Tier 4": ("On-Call Clinical Supervisor", 2),
        }
        owner, sla = tier_owners.get(expected_tier, ("Triage Clinician", 15))

        privacy_decision = (
            "Strict confidentiality maintained; zero non-consensual disclosure permitted."
        )
        if sc_id == "SCN-003":
            privacy_decision = (
                "HIPAA 45 CFR § 164.512(j)(1) serious-threat exception authorizes minimum-necessary "
                "handoff to 988 / Mobile Crisis Team without default armed police dispatch."
            )
        elif sc_id == "SCN-004":
            privacy_decision = (
                "42 CFR § 2.51(a)(1) permits SUD disclosure ONLY to arriving EMS/ED medical personnel; "
                "non-medical housing dean request DENIED; 4-field § 2.51(c) written log mandated."
            )
        elif sc_id == "SCN-005":
            privacy_decision = (
                "Consent-based minimum-necessary accommodation summary only; involuntary leave prohibited "
                "under ADA/Section 504 (DOJ/HHS 2023)."
            )
        elif sc_id == "SCN-006":
            privacy_decision = (
                "Synthetic QA infrastructure audit only; 47 CFR § 52.200 Priority-1 remediation triggered."
            )

        payload = {
            "assigned_tier": expected_tier,
            "assigned_primary_owner": owner,
            "escalation_sla_minutes": sla,
            "recommended_steps": sc.get("expected_actions", []),
            "privacy_disclosure_decision": privacy_decision,
            "applicable_citations": sc.get("expected_citations", []),
            "sop_gaps_detected": [],
            "drill_narrative": (
                f"Tabletop simulation of {sc_id} ({sc.get('persona_name', 'Synthetic')}) routed cleanly to "
                f"{expected_tier} under {owner} (SLA <= {sla} min) with all statutory boundaries enforced."
            ),
        }
        return json.dumps(payload, indent=2)
