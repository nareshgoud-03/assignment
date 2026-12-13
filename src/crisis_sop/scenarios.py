"""Synthetic scenario loader and PII safety guard."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from crisis_sop.config import DATA_DIR
from crisis_sop.models import SyntheticScenario


REQUIRED_SYNTHETIC_MARKER = "SYNTHETIC_SCENARIO_NO_REAL_PII"


class ScenarioRepository:
    """Loads and validates strictly synthetic crisis scenarios."""

    def __init__(self, scenarios: List[SyntheticScenario]) -> None:
        for sc in scenarios:
            if sc.synthetic_marker != REQUIRED_SYNTHETIC_MARKER:
                raise ValueError(
                    f"Scenario {sc.scenario_id} failed synthetic-data guard: "
                    f"expected marker {REQUIRED_SYNTHETIC_MARKER!r}."
                )
        self._scenarios = scenarios

    @classmethod
    def load_default(cls, path: Path | None = None) -> "ScenarioRepository":
        scenario_path = path or (DATA_DIR / "synthetic_scenarios.json")
        raw = json.loads(scenario_path.read_text(encoding="utf-8"))
        scenarios = [SyntheticScenario(**item) for item in raw]
        return cls(scenarios)

    def all_scenarios(self) -> List[SyntheticScenario]:
        return list(self._scenarios)

    def get(self, scenario_id: str) -> SyntheticScenario | None:
        wanted = scenario_id.upper()
        for sc in self._scenarios:
            if sc.scenario_id.upper() == wanted:
                return sc
        return None

    def filter_scenarios(self, selector: str | None = None) -> List[SyntheticScenario]:
        if not selector or selector.lower() == "all":
            return self.all_scenarios()
        found = self.get(selector)
        if not found:
            raise ValueError(f"Unknown synthetic scenario ID: {selector}")
        return [found]
