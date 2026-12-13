"""Configuration and chapter blueprint specifications for the Crisis Response SOP Pipeline."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List


PACKAGE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_ROOT.parent.parent
DATA_DIR = PROJECT_ROOT / "data"


@dataclass(frozen=True)
class RubricDimensionSpec:
    """Definition of one weighted dimension in the SOP evaluation rubric."""

    dimension_id: str
    name: str
    weight: float
    min_score_gate: float
    description: str


RUBRIC_DIMENSIONS: List[RubricDimensionSpec] = [
    RubricDimensionSpec(
        dimension_id="operational_clarity",
        name="Operational Clarity & Actionability",
        weight=0.20,
        min_score_gate=75.0,
        description="Unambiguous step-by-step procedures, SLAs, decision thresholds, and zero vague directives.",
    ),
    RubricDimensionSpec(
        dimension_id="regulatory_precision",
        name="Regulatory & Legal Precision",
        weight=0.22,
        min_score_gate=75.0,
        description="Accurate application of FERPA, HIPAA, 42 CFR Part 2, 988 statutes, and emergency disclosure limits.",
    ),
    RubricDimensionSpec(
        dimension_id="clinical_fidelity",
        name="Clinical & De-Escalation Fidelity",
        weight=0.20,
        min_score_gate=75.0,
        description="Alignment with SAMHSA 2025 Crisis Care pillars, NPSG.15.01.01, and Stanley-Brown Safety Planning.",
    ),
    RubricDimensionSpec(
        dimension_id="role_accountability",
        name="Escalation & Role Accountability",
        weight=0.14,
        min_score_gate=75.0,
        description="Explicit primary owner, backup owner, handoff protocol, and escalation timer for every action.",
    ),
    RubricDimensionSpec(
        dimension_id="citation_verifiability",
        name="Citation & Source Verifiability",
        weight=0.12,
        min_score_gate=75.0,
        description="Every legal/clinical claim anchored to a verified [SRC-*] entry with zero fabricated citations.",
    ),
    RubricDimensionSpec(
        dimension_id="least_restrictive_care",
        name="Inclusivity & Least-Restrictive Care",
        weight=0.12,
        min_score_gate=75.0,
        description="Trauma-informed, non-punitive, culturally responsive care minimizing unnecessary law enforcement or ED use.",
    ),
]

OVERALL_PASS_THRESHOLD = 80.0


@dataclass
class PipelineConfig:
    """Runtime configuration for SOP pipeline execution."""

    provider: str = field(default_factory=lambda: os.getenv("CRISIS_SOP_PROVIDER", "mock"))
    model: str = ""
    output_dir: Path = field(default_factory=lambda: PROJECT_ROOT / "outputs")
    max_revisions: int = 2
    overall_pass_threshold: float = OVERALL_PASS_THRESHOLD
    dimension_pass_threshold: float = 75.0
    deterministic: bool = True
    organization_name: str = "Horizon Meridian University & Community Wellness Network (Synthetic)"
    temperature: float = 0.2
    timeout_seconds: int = 60

    def resolved_model(self) -> str:
        """Return the effective model name for the selected provider."""
        if self.model:
            return self.model
        p = self.provider.lower()
        if p == "mock":
            return "mock-deterministic-v1"
        if p == "openai":
            return os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        if p == "gemini":
            return os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        return "unknown"


def get_rubric_weights() -> Dict[str, float]:
    """Return mapping of dimension_id to rubric weight."""
    return {dim.dimension_id: dim.weight for dim in RUBRIC_DIMENSIONS}
