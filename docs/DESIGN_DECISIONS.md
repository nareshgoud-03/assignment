# Design Decisions & Architectural Decision Records (ADRs)

This document records the explicit engineering, clinical, and regulatory design decisions made for the **Mental Wellness Crisis Response SOP Pipeline**.

---

## ADR-01: 8-Chapter SOP Lifecycle Structure

**Decision:** Structure the SOP into 8 sequential chapters (`CH-01` through `CH-08`) defined in `src/crisis_sop/chapters.py`:

| ID | Chapter Title | Rationale |
|---|---|---|
| `CH-01` | Scope, Governance, Statutory Authority & Privacy Boundaries | Establishes non-negotiable legal boundaries (FERPA, HIPAA, 42 CFR Part 2, 988, ADA/504) before any operational procedure. |
| `CH-02` | Early Recognition, Intake & Validated Triage Screening | Replaces ad-hoc intuition with validated C-SSRS-aligned screening (`[SRC-CSSRS-2011]`, `[SRC-TJC-NPSG-15]`) and ADA communication access. |
| `CH-03` | Tiered Crisis Severity Classification & Escalation Matrix | Maps clinical presentation to 4 unambiguous tiers (Tier 1–4) with numeric SLAs, primary owners, and backup owners. |
| `CH-04` | De-Escalation, Collaborative Safety Planning & Least-Restrictive Care | Operationalizes trauma-informed de-escalation and 6-step Stanley-Brown SPI (`[SRC-SPI-2012]`) while banning coercive no-suicide contracts. |
| `CH-05` | Emergency Disclosures, Warm Handoffs & 988 / Mobile Crisis / EMS Coordination | Separates FERPA, HIPAA, and strict 42 CFR Part 2 medical-only disclosure rules and mandates live warm handoffs (`[SRC-SAMHSA-2025]`). |
| `CH-06` | Stabilization, Safe Transitions, Discharge & Follow-Up Continuity | Addresses high-risk post-discharge windows with 24h/72h/7d contacts and prohibits punitive leave/exclusion (`[SRC-DOJ-HHS-2023]`). |
| `CH-07` | Responder Safety, Postvention, Documentation & Audit Trail | Enforces statutory 4-field `42 CFR § 2.51(c)` logging, synthetic-only training rules, and responder psychological debriefing. |
| `CH-08` | Continuous Quality Improvement, Tabletop Drills & SOP Governance | Mandates quarterly 988 MLTS trunk tests (`[SRC-47CFR-52-200]`), synthetic drills, and annual legal/clinical review. |

---

## ADR-02: Five-Agent Separation of Duties

**Decision:** Separate policy planning, drafting, compliance auditing, scoring, and tabletop stress-testing into five distinct agents (`src/crisis_sop/agents/`):
- **Separation of author vs. auditor:** `SOPDrafterAgent` never scores or approves its own text. `ComplianceReviewerAgent` and `RubricEvaluatorAgent` act as independent gates.
- **Deterministic guardrail overlay:** Even when running with a live LLM (`openai` or `gemini`), `ComplianceReviewerAgent` runs deterministic regex & citation-registry checks so fabricated `[SRC-*]` citations or prohibited practices (e.g., no-suicide contracts, automatic involuntary leave, Part 2 non-medical sharing) are caught with 100% reliability.
- **Empirical stress-testing:** `ScenarioDrillAgent` validates that the compiled SOP actually resolves concrete multi-statute edge cases rather than merely reading well as prose.

---

## ADR-03: Quantitative 6-Dimension Rubric & Hard Pass Gates

**Decision:** Define a weighted 0–100 rubric in `src/crisis_sop/config.py`:

| Dimension | Weight | Min Gate |
|---|---|---|
| Operational Clarity & Actionability (`operational_clarity`) | 0.20 | 75.0 |
| Regulatory & Legal Precision (`regulatory_precision`) | 0.22 | 75.0 |
| Clinical & De-Escalation Fidelity (`clinical_fidelity`) | 0.20 | 75.0 |
| Escalation & Role Accountability (`role_accountability`) | 0.14 | 75.0 |
| Citation & Source Verifiability (`citation_verifiability`) | 0.12 | 75.0 |
| Inclusivity & Least-Restrictive Care (`least_restrictive_care`) | 0.12 | 75.0 |

- **Pass Gate:** A chapter passes **iff** `weighted_score >= 80.0`, **every** dimension score is `>= 75.0`, and `ComplianceReport.passed` is `True` (`0` critical findings, `0` major findings, `0` missing required sources, `0` unknown citations).
- **Compliance Caps:** `RubricEvaluatorAgent` caps `citation_verifiability` and `regulatory_precision` below passing if compliance violations remain, preventing high prose quality from masking statutory errors.

---

## ADR-04: Bounded Revision Workflow

**Decision:** `SOPPipelineOrchestrator.generate_sop` runs a deterministic per-chapter state machine:
`Plan -> Draft (rev 0) -> Compliance Audit -> Rubric Evaluate -> [Pass? Exit : Feed directives -> Revise (up to max_revisions)]`.
Bounding revisions (`--max-revisions`, default `2`) prevents infinite LLM retry loops and bounds token/API cost while automatically fixing recoverable omissions.

---

## ADR-05: Pluggable LLM Providers & Text-Aware Deterministic Mock Mode

**Decision:** Implement `BaseLLMProvider` (`src/crisis_sop/providers/base.py`) with three concrete backends:
1. `DeterministicMockProvider` (`mock`) — Zero credentials, zero network, repeatable outputs, deterministic SHA-256 prompt hashes, and **text-aware** compliance/rubric inspection so tests against flawed drafts actually fail and trigger revisions.
2. `OpenAICompatibleProvider` (`openai`) — Standard `/v1/chat/completions` HTTP client supporting OpenAI, Ollama, vLLM, or compatible endpoints with retry/backoff.
3. `GeminiProvider` (`gemini`) — Direct Google Gemini `generateContent` REST client with retry/backoff.

Using lightweight `requests` HTTP calls avoids heavy SDK dependency conflicts while remaining easy to extend.

---

## ADR-06: CLI Ergonomics & Reproducibility

**Decision:** Provide a subcommand CLI (`crisis-sop` via `click` + `rich`) with machine-readable exit codes (`0` on gate pass, `2` on rubric/drill gate failure) for CI/CD integration, plus `--non-deterministic` opt-in when wall-clock timestamps are desired over byte-identical reproducible builds.
