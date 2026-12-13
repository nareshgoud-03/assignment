# Mental Wellness Crisis Response SOP Pipeline

A multi-agent Applied AI & Python engineering pipeline that plans, drafts, compliance-audits, rubric-scores, and scenario-tests an **8-chapter Mental Wellness Crisis Response Standard Operating Procedure (SOP)**—with a **100% deterministic, credential-free mock provider** alongside live **OpenAI-compatible** and **Google Gemini** providers.

> **Synthetic-Data Guarantee:** All crisis personas, scenarios (`data/synthetic_scenarios.json`), and test fixtures are strictly synthetic (`SYNTHETIC_SCENARIO_NO_REAL_PII`). No real student, patient, or personal data is used anywhere in this repository.

---

## Quickstart (Zero Credentials Required)

```powershell
# 1. Install package in editable mode (or run with PYTHONPATH=src)
pip install -e .

# 2. Generate the full 8-chapter SOP in deterministic mock mode
crisis-sop generate --provider mock --output-dir outputs

# 3. Stress-test the generated SOP against 6 synthetic crisis scenarios
crisis-sop simulate --provider mock --sop-path outputs/SOP_MASTER.md --output-dir outputs

# 4. Re-audit an existing SOP directory
crisis-sop evaluate --provider mock --target-dir outputs

# 5. Inspect the authoritative legal & clinical sources registry
crisis-sop sources
```

*(If `crisis-sop` is not on your PATH, invoke via `python -m crisis_sop ...` with `PYTHONPATH=src`.)*

---

## Architecture Overview

Five specialized agents execute a bounded Plan → Draft → Audit → Score → Revise → Simulate workflow:

1. **`PolicyArchitectAgent`** — Produces a structured chapter blueprint (`ChapterPlan`) mapping regulatory anchors, required sections, operational invariants, and handoff roles.
2. **`SOPDrafterAgent`** — Authors Markdown SOP chapters with primary/backup owners, numeric SLAs, decision tables, and verified `[SRC-*]` citations.
3. **`ComplianceReviewerAgent`** — Runs LLM compliance checks plus deterministic guardrails against FERPA (`34 CFR § 99.36`), HIPAA (`45 CFR § 164.512(j)`), 42 CFR Part 2 (`42 CFR § 2.51`), 988 dialing (`47 CFR § 52.200`), SAMHSA 2025 Crisis Guidelines, Joint Commission `NPSG.15.01.01`, Stanley-Brown SPI, and DOJ/HHS ADA/504 guidance.
4. **`RubricEvaluatorAgent`** — Evaluates each chapter across a weighted 6-dimension rubric (`>= 80.0` overall, `>= 75.0` per dimension, zero critical/major compliance failures) and triggers bounded revisions (`--max-revisions`) if a chapter fails.
5. **`ScenarioDrillAgent`** — Runs tabletop crisis simulations across Tiers 1–4, accessibility accommodations, 42 CFR Part 2 medical emergency disclosures, and 988 PBX failure drills.

---

## Repository Layout

| Path | Purpose |
|---|---|
| `src/crisis_sop/` | Core Python package (`cli.py`, `pipeline.py`, `models.py`, `config.py`, `chapters.py`, `sources.py`, `scenarios.py`, `transcript_export.py`) |
| `src/crisis_sop/agents/` | Five specialized agent implementations + shared `BaseAgent` |
| `src/crisis_sop/providers/` | `DeterministicMockProvider`, `OpenAICompatibleProvider`, `GeminiProvider` |
| `data/sources_registry.json` | Verified authoritative legal, regulatory, and clinical citations (`SRC-*`) |
| `data/synthetic_scenarios.json` | 6 synthetic crisis tabletop scenarios (`SCN-001` .. `SCN-006`) |
| `docs/DESIGN_DECISIONS.md` | Architectural Decision Records (chapters, agents, rubric, CLI, workflow, mock mode) |
| `docs/OPERATOR_MANUAL.md` | Operator guide for running, configuring, and troubleshooting the pipeline |
| `docs/DEVELOPER_MANUAL.md` | Developer guide for extending agents, chapters, providers, and running tests |
| `tests/` | Automated unit & end-to-end test suite |
| `ai_interaction_log/` | Exported, secret-redacted AI interaction transcripts and shareable conversation links |
