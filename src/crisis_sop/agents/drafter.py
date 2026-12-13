"""SOPDrafterAgent: drafts and refines operational SOP chapters with inline citations."""

from __future__ import annotations

from typing import List

from crisis_sop.agents.base import BaseAgent
from crisis_sop.models import ChapterDraft, ChapterPlan, ChapterSpec
from crisis_sop.sources import SourceRegistry


class SOPDrafterAgent(BaseAgent):
    """Generates markdown SOP chapters anchored to verified [SRC-*] identifiers."""

    role_name = "SOPDrafterAgent"

    def draft_chapter(
        self,
        *,
        spec: ChapterSpec,
        plan: ChapterPlan,
        registry: SourceRegistry,
        organization_name: str,
        revision: int = 0,
        revision_directives: List[str] | None = None,
        previous_draft: str | None = None,
    ) -> ChapterDraft:
        sources_block = "\n".join(
            f"- [{s.source_id}] {s.authority} — {s.title} ({s.provision_or_page}): "
            f"{' '.join(s.key_requirements)}"
            for s in registry.sources_for_chapter(spec.chapter_id)
        )
        directives = revision_directives or []
        directives_block = (
            "\nRevision Directives to Address:\n" + "\n".join(f"- {d}" for d in directives)
            if directives
            else ""
        )
        system_prompt = (
            "You are SOPDrafterAgent, an Applied AI & Behavioral Health Crisis Operations writer. "
            "Write a clear, actionable Markdown SOP chapter with numbered sections, markdown tables, "
            "explicit primary/backup owners, numeric SLA timers, and inline [SRC-*] citations from the "
            "provided registry ONLY. Never invent [SRC-*] identifiers. Never include real PII."
        )
        user_prompt = (
            f"Organization: {organization_name}\n"
            f"Chapter: {spec.chapter_id} — {spec.title}\n"
            f"Revision: {revision}\n"
            f"Required Sections: {', '.join(plan.section_outline)}\n"
            f"Mandatory Controls: {'; '.join(plan.mandatory_controls)}\n"
            f"Required Citations: {', '.join(spec.required_sources)}\n"
            f"Verified Registry:\n{sources_block}\n"
            f"{directives_block}\n"
        )
        if previous_draft:
            user_prompt += f"\nPrevious Draft to Improve:\n{previous_draft[:2500]}\n"

        resp = self._call_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            stage="draft_chapter" if revision == 0 else "revise_chapter",
            chapter_id=spec.chapter_id,
            revision=revision,
            json_mode=False,
            metadata={
                "spec": spec.to_dict(),
                "plan": plan.to_dict(),
                "revision_directives": directives,
            },
            summary=f"Drafted {spec.chapter_id} (rev {revision})",
        )
        cited = registry.extract_citations(resp.content)
        words = len(resp.content.split())
        return ChapterDraft(
            chapter_id=spec.chapter_id,
            title=spec.title,
            revision=revision,
            markdown_content=resp.content.strip() + "\n",
            cited_source_ids=cited,
            word_count=words,
        )
