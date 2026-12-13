"""Multi-agent workflow orchestrator for SOP generation, evaluation, and simulation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

from crisis_sop.agents import (
    ComplianceReviewerAgent,
    PolicyArchitectAgent,
    RubricEvaluatorAgent,
    SOPDrafterAgent,
    ScenarioDrillAgent,
)
from crisis_sop.chapters import get_chapter_map, get_chapter_specs
from crisis_sop.config import PipelineConfig
from crisis_sop.models import (
    AgentTraceEvent,
    ChapterDraft,
    ChapterPlan,
    ChapterSpec,
    ComplianceReport,
    RubricEvaluation,
    ScenarioDrillResult,
)
from crisis_sop.providers import create_provider
from crisis_sop.scenarios import ScenarioRepository
from crisis_sop.sources import SourceRegistry


DETERMINISTIC_TIMESTAMP = "2026-12-13T00:00:00Z"


@dataclass
class PipelineResult:
    """In-memory and on-disk summary of a full SOP generation run."""

    output_dir: Path
    master_sop_path: Path
    overall_score: float
    all_passed: bool
    plans: Dict[str, ChapterPlan]
    drafts: Dict[str, ChapterDraft]
    compliance_reports: Dict[str, ComplianceReport]
    rubric_evaluations: Dict[str, RubricEvaluation]
    trace_events: List[AgentTraceEvent]


class SOPPipelineOrchestrator:
    """Coordinates PolicyArchitect, SOPDrafter, ComplianceReviewer, RubricEvaluator, and ScenarioDrill."""

    def __init__(
        self,
        config: PipelineConfig,
        registry: SourceRegistry | None = None,
        scenarios: ScenarioRepository | None = None,
    ) -> None:
        self.config = config
        self.registry = registry or SourceRegistry.load_default()
        self.scenarios = scenarios or ScenarioRepository.load_default()
        self.provider = create_provider(config)
        self.trace_events: List[AgentTraceEvent] = []

        ts_fn = self._timestamp
        self.architect = PolicyArchitectAgent(
            self.provider, temperature=config.temperature, trace_callback=self._record_trace, timestamp_fn=ts_fn
        )
        self.drafter = SOPDrafterAgent(
            self.provider, temperature=config.temperature, trace_callback=self._record_trace, timestamp_fn=ts_fn
        )
        self.compliance = ComplianceReviewerAgent(
            self.provider, temperature=0.0, trace_callback=self._record_trace, timestamp_fn=ts_fn
        )
        self.rubric = RubricEvaluatorAgent(
            self.provider, temperature=0.0, trace_callback=self._record_trace, timestamp_fn=ts_fn
        )
        self.simulator = ScenarioDrillAgent(
            self.provider, temperature=0.0, trace_callback=self._record_trace, timestamp_fn=ts_fn
        )

    def _timestamp(self) -> str:
        if self.config.deterministic:
            return DETERMINISTIC_TIMESTAMP
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def _record_trace(self, event: AgentTraceEvent) -> None:
        # Global monotonic step index across all agents
        event.step_index = len(self.trace_events) + 1
        self.trace_events.append(event)

    def generate_sop(self, chapter_ids: List[str] | None = None) -> PipelineResult:
        """Execute the full multi-agent Plan -> Draft -> Audit -> Score -> Revise loop."""
        self.trace_events.clear()
        specs = get_chapter_specs(chapter_ids)
        out_dir = self.config.output_dir
        chapters_dir = out_dir / "chapters"
        chapters_dir.mkdir(parents=True, exist_ok=True)

        plans: Dict[str, ChapterPlan] = {}
        drafts: Dict[str, ChapterDraft] = {}
        compliance_reports: Dict[str, ComplianceReport] = {}
        rubric_evaluations: Dict[str, RubricEvaluation] = {}

        for spec in specs:
            plan = self.architect.plan_chapter(spec, self.registry)
            plans[spec.chapter_id] = plan

            directives: List[str] = []
            previous_text: str | None = None
            final_draft: ChapterDraft | None = None
            final_comp: ComplianceReport | None = None
            final_rubric: RubricEvaluation | None = None

            for rev in range(self.config.max_revisions + 1):
                draft = self.drafter.draft_chapter(
                    spec=spec,
                    plan=plan,
                    registry=self.registry,
                    organization_name=self.config.organization_name,
                    revision=rev,
                    revision_directives=directives,
                    previous_draft=previous_text,
                )
                comp = self.compliance.review_chapter(
                    spec=spec, draft=draft, registry=self.registry
                )
                rubric_eval = self.rubric.evaluate_chapter(
                    spec=spec,
                    draft=draft,
                    compliance=comp,
                    overall_threshold=self.config.overall_pass_threshold,
                    dimension_threshold=self.config.dimension_pass_threshold,
                )
                final_draft = draft
                final_comp = comp
                final_rubric = rubric_eval
                if rubric_eval.passed:
                    break
                directives = rubric_eval.revision_directives
                previous_text = draft.markdown_content

            assert final_draft is not None and final_comp is not None and final_rubric is not None
            drafts[spec.chapter_id] = final_draft
            compliance_reports[spec.chapter_id] = final_comp
            rubric_evaluations[spec.chapter_id] = final_rubric

            chapter_file = chapters_dir / f"{spec.chapter_id}.md"
            chapter_file.write_text(
                f"# {spec.chapter_id}: {spec.title}\n\n{final_draft.markdown_content}",
                encoding="utf-8",
            )

        overall_score = round(
            sum(r.weighted_score for r in rubric_evaluations.values()) / max(1, len(rubric_evaluations)),
            2,
        )
        all_passed = all(r.passed for r in rubric_evaluations.values())

        master_path = out_dir / "SOP_MASTER.md"
        master_md = self._compile_master_markdown(
            specs=specs,
            drafts=drafts,
            rubric_evaluations=rubric_evaluations,
            overall_score=overall_score,
            all_passed=all_passed,
        )
        master_path.write_text(master_md, encoding="utf-8")

        self._write_reports(
            out_dir=out_dir,
            overall_score=overall_score,
            all_passed=all_passed,
            plans=plans,
            drafts=drafts,
            compliance_reports=compliance_reports,
            rubric_evaluations=rubric_evaluations,
        )

        return PipelineResult(
            output_dir=out_dir,
            master_sop_path=master_path,
            overall_score=overall_score,
            all_passed=all_passed,
            plans=plans,
            drafts=drafts,
            compliance_reports=compliance_reports,
            rubric_evaluations=rubric_evaluations,
            trace_events=list(self.trace_events),
        )

    def evaluate_existing(self, target_dir: Path) -> Dict[str, object]:
        """Re-run ComplianceReviewerAgent and RubricEvaluatorAgent on existing chapters/*.md."""
        self.trace_events.clear()
        chapters_dir = target_dir / "chapters"
        if not chapters_dir.exists():
            raise FileNotFoundError(f"Expected chapters directory at {chapters_dir}")

        chapter_map = get_chapter_map()
        compliance_reports: Dict[str, ComplianceReport] = {}
        rubric_evaluations: Dict[str, RubricEvaluation] = {}

        for md_path in sorted(chapters_dir.glob("CH-*.md")):
            cid = md_path.stem.upper()
            spec = chapter_map.get(cid)
            if not spec:
                continue
            text = md_path.read_text(encoding="utf-8")
            cited = self.registry.extract_citations(text)
            draft = ChapterDraft(
                chapter_id=cid,
                title=spec.title,
                revision=0,
                markdown_content=text,
                cited_source_ids=cited,
                word_count=len(text.split()),
            )
            comp = self.compliance.review_chapter(spec=spec, draft=draft, registry=self.registry)
            rubric_eval = self.rubric.evaluate_chapter(
                spec=spec,
                draft=draft,
                compliance=comp,
                overall_threshold=self.config.overall_pass_threshold,
                dimension_threshold=self.config.dimension_pass_threshold,
            )
            compliance_reports[cid] = comp
            rubric_evaluations[cid] = rubric_eval

        if not rubric_evaluations:
            raise ValueError(f"No valid chapter markdown files found in {chapters_dir}")

        overall_score = round(
            sum(r.weighted_score for r in rubric_evaluations.values()) / len(rubric_evaluations), 2
        )
        all_passed = all(r.passed for r in rubric_evaluations.values())

        (target_dir / "compliance_report.json").write_text(
            json.dumps({k: v.to_dict() for k, v in compliance_reports.items()}, indent=2),
            encoding="utf-8",
        )
        (target_dir / "rubric_evaluation.json").write_text(
            json.dumps(
                {
                    "overall_score": overall_score,
                    "all_passed": all_passed,
                    "chapters": {k: v.to_dict() for k, v in rubric_evaluations.items()},
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return {
            "overall_score": overall_score,
            "all_passed": all_passed,
            "compliance_reports": compliance_reports,
            "rubric_evaluations": rubric_evaluations,
        }

    def simulate_scenarios(
        self,
        *,
        sop_path: Path | None = None,
        scenario_selector: str = "all",
        output_dir: Path | None = None,
    ) -> List[ScenarioDrillResult]:
        """Run synthetic crisis scenarios against the SOP and emit drill reports."""
        self.trace_events.clear()
        out_dir = output_dir or self.config.output_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        resolved_sop = sop_path or (out_dir / "SOP_MASTER.md")
        sop_text = (
            resolved_sop.read_text(encoding="utf-8")
            if resolved_sop.exists()
            else "SOP_MASTER.md not yet generated; evaluating against default statutory baseline."
        )

        selected = self.scenarios.filter_scenarios(scenario_selector)
        results: List[ScenarioDrillResult] = []
        for sc in selected:
            res = self.simulator.run_drill(
                scenario=sc, sop_markdown=sop_text, registry=self.registry
            )
            results.append(res)

        (out_dir / "scenario_drill_results.json").write_text(
            json.dumps([r.to_dict() for r in results], indent=2),
            encoding="utf-8",
        )
        (out_dir / "scenario_drill_report.md").write_text(
            self._format_drill_report(results), encoding="utf-8"
        )
        self._append_trace_file(out_dir / "agent_trace.jsonl")
        return results

    def _compile_master_markdown(
        self,
        *,
        specs: List[ChapterSpec],
        drafts: Dict[str, ChapterDraft],
        rubric_evaluations: Dict[str, RubricEvaluation],
        overall_score: float,
        all_passed: bool,
    ) -> str:
        cited_all: List[str] = []
        for spec in specs:
            for sid in drafts[spec.chapter_id].cited_source_ids:
                if sid not in cited_all and self.registry.contains(sid):
                    cited_all.append(sid)

        gate_status = "PASSED" if all_passed else "NEEDS_REVIEW"
        lines = [
            "# Mental Wellness Crisis Response Standard Operating Procedure (SOP)",
            "",
            f"**Organization:** {self.config.organization_name}  ",
            f"**Generated Timestamp (UTC):** `{self._timestamp()}`  ",
            f"**LLM Provider / Model:** `{self.provider.provider_name}` / `{self.provider.model_name}`  ",
            f"**Overall Rubric Score:** `{overall_score:.2f} / 100.0` (**{gate_status}**)  ",
            "**Data Classification:** Synthetic Operational Policy & Drill Framework (Zero Real PII/PHI)",
            "",
            "---",
            "",
            "## Table of Contents",
            "",
        ]
        for spec in specs:
            score = rubric_evaluations[spec.chapter_id].weighted_score
            rev = drafts[spec.chapter_id].revision
            lines.append(
                f"- [{spec.chapter_id}: {spec.title}](#{spec.chapter_id.lower()}) "
                f"(Score: `{score:.1f}/100`, Revision: `{rev}`)"
            )
        lines.extend(["- [Authoritative Legal, Regulatory & Clinical Bibliography](#authoritative-bibliography)", "", "---", ""])

        for spec in specs:
            draft = drafts[spec.chapter_id]
            lines.append(f'<a id="{spec.chapter_id.lower()}"></a>')
            lines.append(f"# {spec.chapter_id}: {spec.title}")
            lines.append("")
            lines.append(draft.markdown_content.strip())
            lines.append("")
            lines.append("---")
            lines.append("")

        lines.append('<a id="authoritative-bibliography"></a>')
        lines.append("# Authoritative Legal, Regulatory & Clinical Bibliography")
        lines.append("")
        lines.append(self.registry.format_bibliography_markdown(cited_all))
        lines.append("")
        return "\n".join(lines)

    def _write_reports(
        self,
        *,
        out_dir: Path,
        overall_score: float,
        all_passed: bool,
        plans: Dict[str, ChapterPlan],
        drafts: Dict[str, ChapterDraft],
        compliance_reports: Dict[str, ComplianceReport],
        rubric_evaluations: Dict[str, RubricEvaluation],
    ) -> None:
        (out_dir / "compliance_report.json").write_text(
            json.dumps({k: v.to_dict() for k, v in compliance_reports.items()}, indent=2),
            encoding="utf-8",
        )
        (out_dir / "rubric_evaluation.json").write_text(
            json.dumps(
                {
                    "overall_score": overall_score,
                    "all_passed": all_passed,
                    "chapters": {k: v.to_dict() for k, v in rubric_evaluations.items()},
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        manifest = {
            "generated_utc": self._timestamp(),
            "provider": self.provider.provider_name,
            "model": self.provider.model_name,
            "deterministic": self.config.deterministic,
            "overall_score": overall_score,
            "all_passed": all_passed,
            "chapter_count": len(drafts),
            "total_agent_calls": len(self.trace_events),
            "plans": {k: v.to_dict() for k, v in plans.items()},
            "chapters": {
                k: {
                    "revision": d.revision,
                    "word_count": d.word_count,
                    "cited_source_ids": d.cited_source_ids,
                }
                for k, d in drafts.items()
            },
        }
        (out_dir / "pipeline_manifest.json").write_text(
            json.dumps(manifest, indent=2), encoding="utf-8"
        )
        trace_path = out_dir / "agent_trace.jsonl"
        trace_path.write_text(
            "\n".join(json.dumps(ev.to_dict()) for ev in self.trace_events) + "\n",
            encoding="utf-8",
        )

    def _append_trace_file(self, trace_path: Path) -> None:
        existing = trace_path.read_text(encoding="utf-8") if trace_path.exists() else ""
        addition = "\n".join(json.dumps(ev.to_dict()) for ev in self.trace_events)
        if addition:
            trace_path.write_text(existing + addition + "\n", encoding="utf-8")

    def _format_drill_report(self, results: List[ScenarioDrillResult]) -> str:
        passed_count = sum(1 for r in results if r.passed)
        lines = [
            "# Synthetic Crisis Scenario Drill Report",
            "",
            f"**Generated Timestamp (UTC):** `{self._timestamp()}`  ",
            f"**Scenarios Executed:** `{len(results)}` | **Passed:** `{passed_count}/{len(results)}`",
            "",
            "| Scenario | Expected Tier | Assigned Tier | Primary Owner | SLA (min) | Status |",
            "|---|---|---|---|---|---|",
        ]
        for r in results:
            status = "PASS" if r.passed else "FAIL"
            lines.append(
                f"| `{r.scenario_id}` — {r.title} | {r.expected_tier} | {r.assigned_tier} | "
                f"{r.assigned_primary_owner} | {r.escalation_sla_minutes} | **{status}** |"
            )
        lines.append("")
        for r in results:
            lines.extend(
                [
                    f"## {r.scenario_id}: {r.title}",
                    f"- **Assigned Tier / Owner:** `{r.assigned_tier}` — {r.assigned_primary_owner} (`<= {r.escalation_sla_minutes} min`)",
                    f"- **Privacy & Disclosure Decision:** {r.privacy_disclosure_decision}",
                    f"- **Citations Applied:** {', '.join(f'`[{c}]`' for c in r.applicable_citations)}",
                    f"- **Narrative:** {r.drill_narrative}",
                    "- **Action Checklist:**",
                ]
            )
            for idx, step in enumerate(r.recommended_steps, start=1):
                lines.append(f"  {idx}. {step}")
            if r.sop_gaps_detected:
                lines.append(f"- **Gaps Detected:** {'; '.join(r.sop_gaps_detected)}")
            lines.append("")
        return "\n".join(lines)
