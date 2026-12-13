"""ComplianceReviewerAgent: deterministic + LLM regulatory and safety audit."""

from __future__ import annotations

import re
from typing import List

from crisis_sop.agents.base import BaseAgent, parse_json_payload
from crisis_sop.models import ChapterDraft, ChapterSpec, ComplianceFinding, ComplianceReport
from crisis_sop.sources import SourceRegistry


HARD_BANNED_PHRASES = [
    ("RULE-BAN-CONTRACT", "SRC-SPI-2012", r"no[- ]suicide contract", "Replace coercive no-suicide contracts with collaborative 6-step Stanley-Brown Safety Planning."),
    ("RULE-BAN-INVOLUNTARY", "SRC-DOJ-HHS-2023", r"automatic involuntary leave", "Remove automatic involuntary leave; mandate non-punitive individualized accommodations."),
    ("RULE-BAN-PART2-ADMIN", "SRC-42CFR-2-51", r"share sud records with (police|dean|admin)", "Restrict 42 CFR Part 2 emergency disclosures strictly to medical personnel."),
    ("RULE-BAN-988-PREFIX", "SRC-47CFR-52-200", r"require dialing 9 before 988", "Mandate direct 3-digit 988 dialing without prefix barriers."),
]


class ComplianceReviewerAgent(BaseAgent):
    """Audits drafted chapters against statutory, privacy, and clinical safety invariants."""

    role_name = "ComplianceReviewerAgent"

    def review_chapter(
        self,
        *,
        spec: ChapterSpec,
        draft: ChapterDraft,
        registry: SourceRegistry,
    ) -> ComplianceReport:
        system_prompt = (
            "You are ComplianceReviewerAgent, a healthcare/education regulatory auditor. "
            "Audit the SOP chapter for FERPA (34 CFR § 99.36), HIPAA (45 CFR § 164.512(j)), "
            "42 CFR § 2.51 Part 2 medical emergency limits, 47 CFR § 52.200 988 dialing, "
            "SAMHSA 2025, NPSG.15.01.01, and DOJ/HHS ADA/504 guidance. "
            "Return JSON with keys: findings (list of {finding_id, chapter_id, severity, rule_id, source_id, description, remediation}) "
            "and summary (string)."
        )
        user_prompt = (
            f"Chapter: {spec.chapter_id} — {spec.title}\n"
            f"Required Sources: {', '.join(spec.required_sources)}\n"
            f"Operational Invariants: {'; '.join(spec.operational_invariants)}\n\n"
            f"Draft Markdown:\n{draft.markdown_content}"
        )
        resp = self._call_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            stage="compliance_review",
            chapter_id=spec.chapter_id,
            revision=draft.revision,
            json_mode=True,
            metadata={
                "draft_text": draft.markdown_content,
                "required_sources": spec.required_sources,
            },
            summary=f"Audited {spec.chapter_id} (rev {draft.revision})",
        )

        parsed = parse_json_payload(resp.content)
        findings: List[ComplianceFinding] = []
        seen_keys = set()

        for item in parsed.get("findings", []):
            f = ComplianceFinding(
                finding_id=str(item.get("finding_id", f"{spec.chapter_id}-F{len(findings)+1}")),
                chapter_id=spec.chapter_id,
                severity=str(item.get("severity", "MAJOR")).upper(),
                rule_id=str(item.get("rule_id", "RULE-LLM-AUDIT")),
                source_id=str(item.get("source_id", "SRC-SAMHSA-2025")),
                description=str(item.get("description", "")),
                remediation=str(item.get("remediation", "")),
            )
            key = (f.rule_id, f.source_id)
            if key not in seen_keys:
                seen_keys.add(key)
                findings.append(f)

        # Deterministic guardrail layer (enforced identically for both mock and live LLMs)
        _, missing, unknown = registry.verify_citations(draft.markdown_content, spec.required_sources)
        for sid in missing:
            key = ("RULE-REQ-CITATION", sid)
            if key not in seen_keys:
                seen_keys.add(key)
                findings.append(
                    ComplianceFinding(
                        finding_id=f"{spec.chapter_id}-GUARD-M-{sid}",
                        chapter_id=spec.chapter_id,
                        severity="MAJOR",
                        rule_id="RULE-REQ-CITATION",
                        source_id=sid,
                        description=f"Missing mandatory authoritative citation [{sid}].",
                        remediation=f"Add verified citation [{sid}] to the relevant operational section.",
                    )
                )
        for sid in unknown:
            key = ("RULE-NO-FABRICATED-CITE", sid)
            if key not in seen_keys:
                seen_keys.add(key)
                findings.append(
                    ComplianceFinding(
                        finding_id=f"{spec.chapter_id}-GUARD-U-{sid}",
                        chapter_id=spec.chapter_id,
                        severity="CRITICAL",
                        rule_id="RULE-NO-FABRICATED-CITE",
                        source_id=sid,
                        description=f"Unverified citation [{sid}] does not exist in sources_registry.json.",
                        remediation=f"Remove [{sid}] or replace with a verified [SRC-*] entry.",
                    )
                )

        lowered = draft.markdown_content.lower()
        for rule_id, sid, pattern, remediation in HARD_BANNED_PHRASES:
            for m in re.finditer(pattern, lowered):
                window = lowered[max(0, m.start() - 45) : m.end() + 30]
                if any(neg in window for neg in ("ban", "prohibit", "never", "zero", "no coercive", "not ", "reject", "without", "failing")):
                    continue
                key = (rule_id, sid)
                if key not in seen_keys:
                    seen_keys.add(key)
                    findings.append(
                        ComplianceFinding(
                            finding_id=f"{spec.chapter_id}-GUARD-{rule_id}",
                            chapter_id=spec.chapter_id,
                            severity="CRITICAL",
                            rule_id=rule_id,
                            source_id=sid,
                            description=f"Prohibited clinical/legal practice detected ({pattern}).",
                            remediation=remediation,
                        )
                    )

        critical_count = sum(1 for f in findings if f.severity == "CRITICAL")
        major_count = sum(1 for f in findings if f.severity == "MAJOR")
        minor_count = sum(1 for f in findings if f.severity == "MINOR")
        passed = critical_count == 0 and major_count == 0 and not missing and not unknown

        return ComplianceReport(
            chapter_id=spec.chapter_id,
            revision=draft.revision,
            passed=passed,
            critical_count=critical_count,
            major_count=major_count,
            minor_count=minor_count,
            missing_required_sources=missing,
            unknown_citations=unknown,
            findings=findings,
            summary=str(parsed.get("summary", f"Compliance audit complete ({len(findings)} findings).")),
        )
