"""RubricEvaluatorAgent: quantitative 6-dimension SOP quality scoring and gating."""

from __future__ import annotations

from typing import Dict, List

from crisis_sop.agents.base import BaseAgent, parse_json_payload
from crisis_sop.config import OVERALL_PASS_THRESHOLD, RUBRIC_DIMENSIONS
from crisis_sop.models import (
    ChapterDraft,
    ChapterSpec,
    ComplianceReport,
    RubricDimensionScore,
    RubricEvaluation,
)


class RubricEvaluatorAgent(BaseAgent):
    """Scores each SOP chapter against the 6 weighted rubric dimensions."""

    role_name = "RubricEvaluatorAgent"

    def evaluate_chapter(
        self,
        *,
        spec: ChapterSpec,
        draft: ChapterDraft,
        compliance: ComplianceReport,
        overall_threshold: float = OVERALL_PASS_THRESHOLD,
        dimension_threshold: float = 75.0,
    ) -> RubricEvaluation:
        dim_list_text = "\n".join(
            f"- {d.dimension_id} ({d.name}, weight={d.weight}, min_gate={d.min_score_gate}): {d.description}"
            for d in RUBRIC_DIMENSIONS
        )
        system_prompt = (
            "You are RubricEvaluatorAgent, an objective SOP quality scorer. "
            "Score the chapter 0–100 on each of the 6 rubric dimensions below and return JSON with keys: "
            "dimensions (list of {dimension_id, score, rationale}) and revision_directives (list of strings)."
        )
        user_prompt = (
            f"Chapter: {spec.chapter_id} — {spec.title}\n"
            f"Compliance Summary: passed={compliance.passed}, critical={compliance.critical_count}, "
            f"major={compliance.major_count}, missing_sources={compliance.missing_required_sources}, "
            f"unknown_citations={compliance.unknown_citations}\n"
            f"Rubric Dimensions:\n{dim_list_text}\n\n"
            f"Draft Markdown:\n{draft.markdown_content}"
        )
        resp = self._call_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            stage="rubric_evaluation",
            chapter_id=spec.chapter_id,
            revision=draft.revision,
            json_mode=True,
            metadata={
                "draft_text": draft.markdown_content,
                "required_sources": spec.required_sources,
                "required_sections": spec.required_sections,
                "critical_count": compliance.critical_count,
                "major_count": compliance.major_count,
            },
            summary=f"Scored {spec.chapter_id} (rev {draft.revision})",
        )

        parsed = parse_json_payload(resp.content)
        raw_dims: Dict[str, Dict[str, object]] = {
            str(d.get("dimension_id")): d for d in parsed.get("dimensions", [])
        }

        dimension_scores: List[RubricDimensionScore] = []
        weighted_total = 0.0
        directives: List[str] = list(parsed.get("revision_directives", []))

        for spec_dim in RUBRIC_DIMENSIONS:
            raw = raw_dims.get(spec_dim.dimension_id, {})
            score = float(raw.get("score", 70.0))
            # Enforce deterministic compliance caps so critical/missing-cite drafts cannot inflate scores
            if spec_dim.dimension_id == "citation_verifiability" and (
                compliance.unknown_citations or compliance.missing_required_sources
            ):
                penalty = 15.0 * len(compliance.unknown_citations) + 10.0 * len(compliance.missing_required_sources)
                score = min(score, max(30.0, 90.0 - penalty))
            if spec_dim.dimension_id == "regulatory_precision" and compliance.critical_count > 0:
                score = min(score, max(35.0, 74.0 - 10.0 * (compliance.critical_count - 1)))

            score = max(0.0, min(100.0, round(score, 2)))
            gate = max(dimension_threshold, spec_dim.min_score_gate)
            passed_gate = score >= gate
            weighted_total += score * spec_dim.weight
            rationale = str(raw.get("rationale", "Evaluated against blueprint criteria."))
            dimension_scores.append(
                RubricDimensionScore(
                    dimension_id=spec_dim.dimension_id,
                    name=spec_dim.name,
                    weight=spec_dim.weight,
                    score=score,
                    min_gate=gate,
                    passed_gate=passed_gate,
                    rationale=rationale,
                )
            )
            if not passed_gate:
                msg = f"Improve {spec_dim.name} (scored {score:.1f} < {gate:.1f}): {rationale}"
                if msg not in directives:
                    directives.append(msg)

        for finding in compliance.findings:
            if finding.severity in ("CRITICAL", "MAJOR"):
                directives.append(f"[{finding.rule_id}] {finding.remediation}")

        all_dims_passed = all(d.passed_gate for d in dimension_scores)
        passed = (
            weighted_total >= overall_threshold
            and all_dims_passed
            and compliance.passed
        )

        return RubricEvaluation(
            chapter_id=spec.chapter_id,
            revision=draft.revision,
            weighted_score=round(weighted_total, 2),
            overall_threshold=overall_threshold,
            passed=passed,
            dimension_scores=dimension_scores,
            revision_directives=directives,
        )
