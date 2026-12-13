# Developer Manual — Mental Wellness Crisis Response SOP Pipeline

**Target Audience:** Software Engineers, Applied AI Engineers, and Reviewers maintaining or extending the codebase.

---

## 1. System Architecture

```
                         +-----------------------------+
                         |        CLI (cli.py)         |
                         | generate|evaluate|simulate  |
                         +--------------+--------------+
                                        |
                                        v
+-------------------+    +-----------------------------+    +----------------------+
|  SourceRegistry   +--->|  SOPPipelineOrchestrator    |<---+  ScenarioRepository  |
| sources_registry  |    |        (pipeline.py)        |    | synthetic_scenarios  |
+-------------------+    +--------------+--------------+    +----------------------+
                                        |
        +---------------+---------------+---------------+---------------+
        v               v               v               v               v
+---------------+ +-----------+ +---------------+ +-----------+ +---------------+
| PolicyArchitect| |SOPDrafter | |ComplianceRev. | |RubricEval.| |ScenarioDrill  |
+-------+-------+ +-----+-----+ +-------+-------+ +-----+-----+ +-------+-------+
        |               |               |               |               |
        +---------------+---------------+---------------+---------------+
                                        |
                                        v
                         +-----------------------------+
                         |   BaseLLMProvider (base.py) |
                         | mock | openai | gemini      |
                         +-----------------------------+
```

---

## 2. Module Reference

| Module | Key Symbols | Responsibility |
|---|---|---|
| `crisis_sop.config` | `PipelineConfig`, `RUBRIC_DIMENSIONS`, `OVERALL_PASS_THRESHOLD` | Runtime configuration and weighted 6-dimension rubric schema. |
| `crisis_sop.models` | `SourceRecord`, `ChapterSpec`, `ChapterPlan`, `ChapterDraft`, `ComplianceReport`, `RubricEvaluation`, `SyntheticScenario`, `ScenarioDrillResult`, `AgentTraceEvent` | Typed dataclasses with `to_dict()` serialization. |
| `crisis_sop.sources` | `SourceRegistry` | Loads `data/sources_registry.json`, extracts `[SRC-*]` tags via regex, verifies missing/unknown citations. |
| `crisis_sop.chapters` | `CHAPTER_SPECS`, `get_chapter_specs`, `get_chapter_map` | Blueprint of `CH-01` .. `CH-08` with required sources, sections, and invariants. |
| `crisis_sop.scenarios` | `ScenarioRepository`, `REQUIRED_SYNTHETIC_MARKER` | Loads `data/synthetic_scenarios.json` and enforces synthetic-only marker validation at load time. |
| `crisis_sop.providers` | `BaseLLMProvider`, `DeterministicMockProvider`, `OpenAICompatibleProvider`, `GeminiProvider`, `create_provider` | Pluggable completion backends with unified `LLMRequest` / `LLMResponse` telemetry. |
| `crisis_sop.agents` | `PolicyArchitectAgent`, `SOPDrafterAgent`, `ComplianceReviewerAgent`, `RubricEvaluatorAgent`, `ScenarioDrillAgent` | Five role-isolated agents sharing `BaseAgent` JSON extraction and trace logging. |
| `crisis_sop.pipeline` | `SOPPipelineOrchestrator`, `PipelineResult` | Coordinates per-chapter bounded revision loops, master compilation, and report emission. |
| `crisis_sop.transcript_export` | `export_jsonl_transcript`, `redact_secrets` | Exports and scrubs API credentials from AI session logs into `ai_interaction_log/`. |

---

## 3. Agent Contracts & Guardrails

### Deterministic Guardrail Layer in `ComplianceReviewerAgent`
Regardless of whether `mock`, `openai`, or `gemini` is used, `ComplianceReviewerAgent.review_chapter()` always executes deterministic checks after parsing the LLM response:
1. **Citation Registry Verification:** `SourceRegistry.verify_citations()` flags every missing required `[SRC-*]` as `MAJOR` and every unrecognized `[SRC-*]` as `CRITICAL`.
2. **Prohibited Practice Scanner:** Scans for affirmative occurrences (excluding negated bans/prohibitions in a local context window) of banned clinical/legal practices (`HARD_BANNED_PHRASES`), emitting `CRITICAL` findings.

### Score Capping in `RubricEvaluatorAgent`
To prevent a fluent LLM draft from passing the `80.0` gate while violating statutory rules:
- Missing/unknown citations cap `citation_verifiability`.
- Any `CRITICAL` compliance finding caps `regulatory_precision` below the `75.0` dimension gate.
- `RubricEvaluation.passed` requires `weighted_score >= overall_threshold`, `all(dim.passed_gate)`, **and** `compliance.passed`.

---

## 4. Extending the Pipeline

### Adding a New Authoritative Source
1. Add a verified entry to `data/sources_registry.json` with exact `source_id`, `title`, `authority`, `publication_date`, `provision_or_page`, `url`, `key_requirements`, and `applicable_chapters`.
2. Add the `source_id` to `required_sources` on the corresponding `ChapterSpec` in `src/crisis_sop/chapters.py`.

### Adding a New LLM Provider (e.g., Anthropic)
1. Subclass `BaseLLMProvider` in `src/crisis_sop/providers/anthropic_provider.py` and implement `generate(request: LLMRequest) -> LLMResponse`.
2. Register the provider name in `create_provider()` (`src/crisis_sop/providers/__init__.py`) and `PipelineConfig.resolved_model()` (`src/crisis_sop/config.py`).
3. Add the CLI choice in `src/crisis_sop/cli.py`.

### Adding a New Synthetic Scenario
1. Append an object to `data/synthetic_scenarios.json` containing `"synthetic_marker": "SYNTHETIC_SCENARIO_NO_REAL_PII"`.
2. Update `DeterministicMockProvider._handle_scenario` if custom deterministic mock narratives are desired for the new `scenario_id`.

---

## 5. Testing

Run the automated test suite using `unittest` (zero extra dependencies) or `pytest`:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

Test coverage includes:
- Authoritative source registry validation & citation extraction
- Synthetic scenario PII marker enforcement
- Byte-identical deterministic mock pipeline reproducibility
- Flawed-draft detection (`ComplianceReviewerAgent` + `RubricEvaluatorAgent`) and revision-loop recovery
- All 6 synthetic scenario drills (`SCN-001` .. `SCN-006`)
- CLI command execution (`generate`, `evaluate`, `simulate`, `sources`)
- Secret redaction in `transcript_export.py`
