"""Chapter specifications for the 8-chapter Mental Wellness Crisis Response SOP."""

from __future__ import annotations

from typing import Dict, List

from crisis_sop.models import ChapterSpec


CHAPTER_SPECS: List[ChapterSpec] = [
    ChapterSpec(
        chapter_id="CH-01",
        order=1,
        title="Scope, Governance, Statutory Authority & Privacy Boundaries",
        purpose=(
            "Establish organizational scope, non-punitive behavioral-health-first governance, "
            "and strict legal boundaries governing FERPA, HIPAA, 42 CFR Part 2, 988 routing, and civil rights."
        ),
        target_roles=["Crisis Response Director", "Privacy & Legal Officer", "Campus/Clinical Leadership"],
        required_sources=[
            "SRC-SAMHSA-2025",
            "SRC-PL116-172",
            "SRC-47CFR-52-200",
            "SRC-FERPA-99-36",
            "SRC-HIPAA-164-512J",
            "SRC-42CFR-2-51",
            "SRC-DOJ-HHS-2023",
        ],
        required_sections=[
            "Purpose & Operational Scope",
            "Authoritative Legal & Privacy Matrix",
            "Non-Discrimination & Behavioral-Health-First Mandate",
            "Prohibited Practices & Boundary Rules",
        ],
        operational_invariants=[
            "Blanket disclosure of mental health or SUD records without case-by-case emergency determination is strictly prohibited.",
            "Internal telephony/VoIP systems must route 988 directly with zero prefix barriers.",
            "All emergency scenarios must prioritize behavioral-health-led response over punitive disciplinary or default police dispatch.",
        ],
    ),
    ChapterSpec(
        chapter_id="CH-02",
        order=2,
        title="Early Recognition, Intake & Validated Triage Screening",
        purpose=(
            "Define trauma-informed intake channels, communication accessibility, and structured screening "
            "protocols using validated instruments rather than ad-hoc judgment."
        ),
        target_roles=["First-Contact Intake Specialist", "Peer Navigator", "Triage Clinician"],
        required_sources=["SRC-SAMHSA-2025", "SRC-TJC-NPSG-15", "SRC-CSSRS-2011", "SRC-DOJ-HHS-2023"],
        required_sections=[
            "24/7 Intake Channels & Accessibility",
            "Validated Screening Protocol (C-SSRS Alignment)",
            "Immediate Red-Flag Triage Checklist",
            "Intake Documentation & Consent Workflow",
        ],
        operational_invariants=[
            "Every individual expressing distress or behavioral health concerns receives validated screening.",
            "Effective communication accommodations (interpreters, AAC, text-based intake) must be offered immediately.",
        ],
    ),
    ChapterSpec(
        chapter_id="CH-03",
        order=3,
        title="Tiered Crisis Severity Classification & Escalation Matrix",
        purpose=(
            "Standardize four crisis severity tiers (Tier 1 Low through Tier 4 Imminent) with explicit "
            "SLA timers, primary/backup owners, and SAMHSA-aligned response pathways."
        ),
        target_roles=["Triage Clinician", "Shift Supervisor", "Mobile Crisis Coordinator"],
        required_sources=["SRC-SAMHSA-2025", "SRC-PL116-172", "SRC-FERPA-99-36", "SRC-TJC-NPSG-15", "SRC-CSSRS-2011"],
        required_sections=[
            "Four-Tier Severity Classification Table",
            "Escalation SLAs & Role Accountability Matrix",
            "Mandatory Re-Tiering Triggers",
        ],
        operational_invariants=[
            "Tier 4 (Imminent) triggers immediate <2 minute warm handoff and life-safety activation.",
            "Every tier defines both a primary owner and a backup owner with explicit escalation timers.",
        ],
    ),
    ChapterSpec(
        chapter_id="CH-04",
        order=4,
        title="De-Escalation, Collaborative Safety Planning & Least-Restrictive Care",
        purpose=(
            "Operationalize trauma-informed verbal de-escalation, the 6-step Stanley-Brown Safety Planning "
            "Intervention, and lethal means safety while prohibiting coercive no-suicide contracts."
        ),
        target_roles=["Crisis Clinician", "Mobile Crisis Team Lead", "Peer Support Specialist"],
        required_sources=["SRC-SAMHSA-2025", "SRC-TJC-NPSG-15", "SRC-SPI-2012", "SRC-DOJ-HHS-2023"],
        required_sections=[
            "Trauma-Informed De-Escalation Protocol",
            "6-Step Collaborative Safety Plan (Stanley-Brown SPI)",
            "Lethal Means Counseling & Least-Restrictive Standard",
        ],
        operational_invariants=[
            "Coercive 'no-suicide contracts' are banned; staff must author a collaborative 6-step Safety Plan.",
            "Law enforcement co-response is restricted to verified physical weapon/imminent violence threats.",
        ],
    ),
    ChapterSpec(
        chapter_id="CH-05",
        order=5,
        title="Emergency Disclosures, Warm Handoffs & 988 / Mobile Crisis / EMS Coordination",
        purpose=(
            "Govern lawful non-consensual emergency disclosures across FERPA, HIPAA, and 42 CFR Part 2, "
            "alongside warm handoff scripts for 988, Mobile Crisis Teams, and EMS."
        ),
        target_roles=["On-Call Clinical Supervisor", "Privacy Officer", "Dispatch Liaison"],
        required_sources=[
            "SRC-SAMHSA-2025",
            "SRC-PL116-172",
            "SRC-47CFR-52-200",
            "SRC-FERPA-99-36",
            "SRC-HIPAA-164-512J",
            "SRC-42CFR-2-51",
            "SRC-DOJ-HHS-2023",
        ],
        required_sections=[
            "Statutory Emergency Disclosure Decision Gate",
            "988 Lifeline & Mobile Crisis Team Warm Handoff Protocol",
            "42 CFR Part 2 SUD Medical Emergency Rule",
            "Emergency Contact & EMS Coordination Checklist",
        ],
        operational_invariants=[
            "Part 2 SUD records may only be disclosed to medical personnel for a bona fide medical emergency, never to general non-medical administrators.",
            "Warm handoffs require staying on the line/in-person until the receiving team confirms custody of care.",
        ],
    ),
    ChapterSpec(
        chapter_id="CH-06",
        order=6,
        title="Stabilization, Safe Transitions, Discharge & Follow-Up Continuity",
        purpose=(
            "Ensure seamless transitions from crisis stabilization or hospital settings back to daily life "
            "with structured 24h/72h/7d follow-up contacts and non-punitive accommodations."
        ),
        target_roles=["Care Transition Coordinator", "Case Manager", "Academic/HR Accommodation Liaison"],
        required_sources=["SRC-SAMHSA-2025", "SRC-TJC-NPSG-15", "SRC-SPI-2012", "SRC-DOJ-HHS-2023"],
        required_sections=[
            "Warm Discharge & Crisis Stabilization Handoff",
            "24-Hour, 72-Hour & 7-Day Continuity Cadence",
            "Non-Punitive Re-Entry & Reasonable Accommodations",
        ],
        operational_invariants=[
            "Zero punitive suspension or mandatory withdrawal solely due to a mental health crisis.",
            "First follow-up contact must occur within 24 hours of crisis resolution or facility discharge.",
        ],
    ),
    ChapterSpec(
        chapter_id="CH-07",
        order=7,
        title="Responder Safety, Postvention, Documentation & Audit Trail",
        purpose=(
            "Define mandatory written disclosure logs (including 42 CFR § 2.51(c) elements), synthetic-only "
            "training data rules, postvention support, and responder psychological debriefing."
        ),
        target_roles=["Documentation & Audit Lead", "Shift Supervisor", "Peer Debrief Coordinator"],
        required_sources=["SRC-FERPA-99-36", "SRC-HIPAA-164-512J", "SRC-42CFR-2-51"],
        required_sections=[
            "Mandatory Emergency Disclosure Audit Log Schema",
            "Incident Record Retention & Synthetic Training Data Policy",
            "Responder Safety & Postvention Support Protocol",
        ],
        operational_invariants=[
            "Every Part 2 medical emergency disclosure logs recipient clinician/institution, discloser, timestamp, and emergency nature.",
            "Training simulations and AI pipelines must strictly use synthetic personas and zero real PII/PHI.",
        ],
    ),
    ChapterSpec(
        chapter_id="CH-08",
        order=8,
        title="Continuous Quality Improvement, Tabletop Drills & SOP Governance",
        purpose=(
            "Establish quarterly tabletop drill cadence, quantitative KPIs, telephony 988 verification tests, "
            "and annual legal/clinical SOP revision governance."
        ),
        target_roles=["Quality Improvement Lead", "Crisis Response Director", "Training Officer"],
        required_sources=["SRC-SAMHSA-2025", "SRC-47CFR-52-200", "SRC-TJC-NPSG-15"],
        required_sections=[
            "Quality Assurance Metrics & Thresholds",
            "Quarterly Synthetic Scenario Drill Protocol",
            "Telephony Verification & Annual Policy Review Cycle",
        ],
        operational_invariants=[
            "988 direct dialing from campus/enterprise phones must be test-verified quarterly.",
            "All SOP revisions must pass the 6-dimension quality rubric (>=80/100) before publication.",
        ],
    ),
]


def get_chapter_specs(chapter_ids: List[str] | None = None) -> List[ChapterSpec]:
    """Return all chapter specs or a filtered subset preserving blueprint order."""
    if not chapter_ids or "all" in [c.lower() for c in chapter_ids]:
        return list(CHAPTER_SPECS)
    wanted = {c.upper() for c in chapter_ids}
    selected = [ch for ch in CHAPTER_SPECS if ch.chapter_id in wanted]
    if not selected:
        raise ValueError(f"No matching chapter IDs found for: {chapter_ids}")
    return selected


def get_chapter_map() -> Dict[str, ChapterSpec]:
    return {ch.chapter_id: ch for ch in CHAPTER_SPECS}
