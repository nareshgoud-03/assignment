# Operator Manual — Mental Wellness Crisis Response SOP Pipeline

**Target Audience:** Crisis Response Directors, Clinical Supervisors, Compliance/Privacy Officers, QA & Training Leads, and Assessment Reviewers.

---

## 1. Prerequisites & Installation

- **Python:** 3.11+ (tested on Python 3.13.5)
- **Dependencies:** `click`, `requests`, `rich` (see `requirements.txt`)

```powershell
# From the repository root:
python -m pip install -r requirements.txt
python -m pip install -e . --no-build-isolation
```

If you prefer not to install the package globally, set `PYTHONPATH=src` and invoke `python -m crisis_sop`.

---

## 2. Running in Deterministic Mock Mode (No Credentials Needed)

Mock mode is the default and requires zero API keys or network connectivity:

```powershell
crisis-sop generate --provider mock --output-dir outputs
```

### Generated Artifacts in `outputs/`

| Artifact | Description |
|---|---|
| `SOP_MASTER.md` | Compiled 8-chapter SOP with Table of Contents, pass/fail gate badge, and authoritative Bibliography. |
| `chapters/CH-01.md` .. `CH-08.md` | Individual chapter Markdown files for modular policy distribution. |
| `compliance_report.json` | Detailed per-chapter findings, severity counts (`CRITICAL`/`MAJOR`/`MINOR`), and citation checks. |
| `rubric_evaluation.json` | 6-dimension weighted scores (`0–100`), gate status, and revision directives. |
| `pipeline_manifest.json` | Run metadata (provider, model, determinism flag, total agent calls, chapter word counts). |
| `agent_trace.jsonl` | Step-by-step telemetry log of every agent invocation (`prompt_hash`, latency, token counts). |

---

## 3. Running Synthetic Crisis Tabletop Drills

Stress-test the compiled SOP against the 6 synthetic crisis scenarios in `data/synthetic_scenarios.json`:

```powershell
# Run all 6 synthetic drills
crisis-sop simulate --provider mock --sop-path outputs/SOP_MASTER.md --output-dir outputs

# Run a single scenario (e.g., 42 CFR Part 2 overdose & non-medical dean request)
crisis-sop simulate --provider mock --scenario SCN-004 --sop-path outputs/SOP_MASTER.md --output-dir outputs
```

Outputs created:
- `outputs/scenario_drill_report.md` — Human-readable drill table and action checklists.
- `outputs/scenario_drill_results.json` — Machine-readable pass/fail results.

---

## 4. Re-Evaluating Edited SOP Chapters

If clinical or legal staff manually edit a file under `outputs/chapters/CH-*.md`, re-run the automated compliance and rubric gate before publishing:

```powershell
crisis-sop evaluate --provider mock --target-dir outputs
```

- Exit code `0`: All chapters passed compliance and rubric gates (`>= 80.0` overall, `>= 75.0` per dimension).
- Exit code `2`: One or more chapters failed a gate. Inspect `outputs/compliance_report.json` and `outputs/rubric_evaluation.json`.

---

## 5. Running with a Live LLM Provider

### Option A: OpenAI or OpenAI-Compatible Endpoint (OpenAI, Ollama, vLLM)

```powershell
$env:OPENAI_API_KEY = "your-api-key"
$env:OPENAI_MODEL = "gpt-4o-mini"
crisis-sop generate --provider openai --output-dir outputs_live
```

For local Ollama (`http://localhost:11434/v1`):

```powershell
$env:OPENAI_BASE_URL = "http://localhost:11434/v1"
$env:OPENAI_MODEL = "llama3.1"
crisis-sop generate --provider openai --output-dir outputs_ollama
```

### Option B: Google Gemini REST API

```powershell
$env:GEMINI_API_KEY = "your-gemini-key"
$env:GEMINI_MODEL = "gemini-2.5-flash"
crisis-sop generate --provider gemini --output-dir outputs_gemini
```

---

## 6. Operational Quick-Reference: Crisis Severity Tiers

| Tier | Summary | Primary Owner | Backup Owner | Escalation SLA |
|---|---|---|---|---|
| **Tier 1** | Passive distress; negative C-SSRS active ideation/plan/intent | Peer Navigator / Intake Specialist | Care Coordinator | `<= 30 min` referral |
| **Tier 2** | Active suicidal ideation *without* plan/intent; safety-plan receptive | Triage Clinician | On-Call Clinical Supervisor | `<= 15 min` clinician join |
| **Tier 3** | Active ideation *with* plan or acute agitation; no weapon/medical instability | Mobile Crisis Coordinator | Shift Supervisor | `<= 5 min` 988/MCT dispatch |
| **Tier 4** | Active self-harm, suspected overdose, imminent intent/means | On-Call Clinical Supervisor | Crisis Response Director | `< 2 min` 911 EMS activation |

---

## 7. Privacy & Synthetic Data Guardrails

- **Never input real student, patient, or employee PII/PHI** into the CLI, scenario files, or live LLM prompts.
- Every scenario in `data/synthetic_scenarios.json` must carry `"synthetic_marker": "SYNTHETIC_SCENARIO_NO_REAL_PII"`.
- For **42 CFR Part 2** SUD medical emergencies (`42 CFR § 2.51`), disclosures without written consent are permitted **only to medical personnel**, never to non-medical administrators, and must log all four `§ 2.51(c)` fields.

---

## 8. Troubleshooting

| Symptom | Cause | Resolution |
|---|---|---|
| `OPENAI_API_KEY is not set` / `GEMINI_API_KEY is not set` | Live provider selected without env var | Export the API key or pass `--provider mock`. |
| CLI exits with code `2` | Chapter failed rubric (`<80`) or compliance gate | Check `compliance_report.json` / `rubric_evaluation.json` for `revision_directives`. |
| `Scenario ... failed synthetic-data guard` | Missing `SYNTHETIC_SCENARIO_NO_REAL_PII` marker | Verify `data/synthetic_scenarios.json` uses synthetic-only markers. |
