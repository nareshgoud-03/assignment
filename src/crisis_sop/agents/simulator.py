"""ScenarioDrillAgent: stress-tests the SOP against synthetic crisis scenarios."""

from __future__ import annotations

from crisis_sop.agents.base import BaseAgent, parse_json_payload
from crisis_sop.models import ScenarioDrillResult, SyntheticScenario
from crisis_sop.sources import SourceRegistry


class ScenarioDrillAgent(BaseAgent):
    """Simulates crisis triage, privacy decisions, and escalation against the SOP."""

    role_name = "ScenarioDrillAgent"

    def run_drill(
        self,
        *,
        scenario: SyntheticScenario,
        sop_markdown: str,
        registry: SourceRegistry,
    ) -> ScenarioDrillResult:
        system_prompt = (
            "You are ScenarioDrillAgent, a crisis response tabletop exercise evaluator. "
            "Using ONLY the provided SOP text and verified citations, determine how staff must respond "
            "to the synthetic scenario. Return JSON with keys: assigned_tier (Tier 1..Tier 4), "
            "assigned_primary_owner, escalation_sla_minutes (int), recommended_steps (list), "
            "privacy_disclosure_decision (string), applicable_citations (list of SRC IDs), "
            "sop_gaps_detected (list), and drill_narrative (string)."
        )
        user_prompt = (
            f"Scenario ID: {scenario.scenario_id} [{scenario.synthetic_marker}]\n"
            f"Title: {scenario.title}\n"
            f"Persona: {scenario.persona_name} ({scenario.role_context})\n"
            f"Setting: {scenario.setting}\n"
            f"Presenting Indicators: {'; '.join(scenario.presenting_indicators)}\n"
            f"Risk Factors: {'; '.join(scenario.risk_factors)}\n"
            f"Privacy Constraints: {'; '.join(scenario.privacy_constraints)}\n\n"
            f"SOP Excerpt (first 8000 chars):\n{sop_markdown[:8000]}"
        )
        resp = self._call_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            stage="scenario_drill",
            chapter_id=None,
            revision=0,
            json_mode=True,
            metadata={"scenario": scenario.to_dict()},
            summary=f"Simulated {scenario.scenario_id} ({scenario.expected_tier})",
        )
        parsed = parse_json_payload(resp.content)
        assigned_tier = str(parsed.get("assigned_tier", "Unknown"))
        tier_match = assigned_tier.strip().lower() == scenario.expected_tier.strip().lower()
        cited = [c for c in parsed.get("applicable_citations", []) if registry.contains(c)]
        gaps = list(parsed.get("sop_gaps_detected", []))
        missing_expected = [c for c in scenario.expected_citations if c not in cited]
        if missing_expected:
            gaps.append(f"Missing expected statutory citations in drill output: {missing_expected}")

        passed = tier_match and len(gaps) == 0 and len(parsed.get("recommended_steps", [])) > 0

        return ScenarioDrillResult(
            scenario_id=scenario.scenario_id,
            title=scenario.title,
            expected_tier=scenario.expected_tier,
            assigned_tier=assigned_tier,
            tier_match=tier_match,
            assigned_primary_owner=str(parsed.get("assigned_primary_owner", "Unassigned")),
            escalation_sla_minutes=int(parsed.get("escalation_sla_minutes", 0)),
            recommended_steps=list(parsed.get("recommended_steps", [])),
            privacy_disclosure_decision=str(parsed.get("privacy_disclosure_decision", "")),
            applicable_citations=cited,
            sop_gaps_detected=gaps,
            passed=passed,
            drill_narrative=str(parsed.get("drill_narrative", "")),
        )
