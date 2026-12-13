"""PolicyArchitectAgent: plans chapter outlines and regulatory invariants."""

from __future__ import annotations

from crisis_sop.agents.base import BaseAgent, parse_json_payload
from crisis_sop.models import ChapterPlan, ChapterSpec
from crisis_sop.sources import SourceRegistry


class PolicyArchitectAgent(BaseAgent):
    """Creates a structured architectural blueprint before chapter drafting."""

    role_name = "PolicyArchitectAgent"

    def plan_chapter(self, spec: ChapterSpec, registry: SourceRegistry) -> ChapterPlan:
        sources_text = "\n".join(
            f"- [{s.source_id}] {s.title} ({s.provision_or_page}): {'; '.join(s.key_requirements)}"
            for s in registry.sources_for_chapter(spec.chapter_id)
        )
        system_prompt = (
            "You are PolicyArchitectAgent, a senior behavioral health crisis policy architect. "
            "Produce a concise JSON architectural plan with keys: chapter_id, title, "
            "regulatory_anchors (list of SRC IDs), section_outline (list), mandatory_controls (list), "
            "handoff_interfaces (list), and risk_focus (string)."
        )
        user_prompt = (
            f"Chapter: {spec.chapter_id} — {spec.title}\n"
            f"Purpose: {spec.purpose}\n"
            f"Target Roles: {', '.join(spec.target_roles)}\n"
            f"Required Sections: {', '.join(spec.required_sections)}\n"
            f"Operational Invariants: {'; '.join(spec.operational_invariants)}\n"
            f"Authoritative Sources:\n{sources_text}\n"
        )
        resp = self._call_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            stage="plan_chapter",
            chapter_id=spec.chapter_id,
            json_mode=True,
            metadata=spec.to_dict(),
            summary=f"Planned blueprint for {spec.chapter_id}",
        )
        data = parse_json_payload(resp.content)
        return ChapterPlan(
            chapter_id=data.get("chapter_id", spec.chapter_id),
            title=data.get("title", spec.title),
            regulatory_anchors=list(data.get("regulatory_anchors", spec.required_sources)),
            section_outline=list(data.get("section_outline", spec.required_sections)),
            mandatory_controls=list(data.get("mandatory_controls", spec.operational_invariants)),
            handoff_interfaces=list(data.get("handoff_interfaces", spec.target_roles)),
            risk_focus=str(data.get("risk_focus", spec.purpose)),
        )
