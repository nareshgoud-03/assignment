# Mental Wellness Crisis Response Standard Operating Procedure (SOP)

**Organization:** Horizon Meridian University & Community Wellness Network (Synthetic)  
**Generated Timestamp (UTC):** `2026-12-13T00:00:00Z`  
**LLM Provider / Model:** `mock` / `mock-deterministic-v1`  
**Overall Rubric Score:** `91.91 / 100.0` (**PASSED**)  
**Data Classification:** Synthetic Operational Policy & Drill Framework (Zero Real PII/PHI)

---

## Table of Contents

- [CH-01: Scope, Governance, Statutory Authority & Privacy Boundaries](#ch-01) (Score: `92.1/100`, Revision: `0`)
- [CH-02: Early Recognition, Intake & Validated Triage Screening](#ch-02) (Score: `92.1/100`, Revision: `0`)
- [CH-03: Tiered Crisis Severity Classification & Escalation Matrix](#ch-03) (Score: `92.1/100`, Revision: `0`)
- [CH-04: De-Escalation, Collaborative Safety Planning & Least-Restrictive Care](#ch-04) (Score: `90.9/100`, Revision: `0`)
- [CH-05: Emergency Disclosures, Warm Handoffs & 988 / Mobile Crisis / EMS Coordination](#ch-05) (Score: `92.1/100`, Revision: `0`)
- [CH-06: Stabilization, Safe Transitions, Discharge & Follow-Up Continuity](#ch-06) (Score: `92.1/100`, Revision: `0`)
- [CH-07: Responder Safety, Postvention, Documentation & Audit Trail](#ch-07) (Score: `92.1/100`, Revision: `0`)
- [CH-08: Continuous Quality Improvement, Tabletop Drills & SOP Governance](#ch-08) (Score: `92.1/100`, Revision: `0`)
- [Authoritative Legal, Regulatory & Clinical Bibliography](#authoritative-bibliography)

---

<a id="ch-01"></a>
# CH-01: Scope, Governance, Statutory Authority & Privacy Boundaries

## 1. Purpose & Operational Scope

This Standard Operating Procedure (SOP) establishes the mandatory behavioral-health-first crisis response framework for **Horizon Meridian University & Community Wellness Network (Synthetic)**. All procedures align with the three national crisis system pillars—*Someone to Contact*, *Someone to Respond*, and *A Safe Place for Help*—defined by SAMHSA (`[SRC-SAMHSA-2025]`) and incorporate federal civil rights, privacy, and telecommunications mandates (`[SRC-DOJ-HHS-2023]`, `[SRC-PL116-172]`, `[SRC-47CFR-52-200]`).

- **Primary Owner:** Crisis Response Director (backup: Privacy & Legal Officer)
- **Activation Scope:** Applies 24/7 to campus wellness portals, telehealth lines, clinic intake desks, residence corridors, and community mobile response handoffs.
- **Synthetic Operations Rule:** All training drills, AI evaluations, and QA telemetry use strictly synthetic scenarios with zero real student, patient, or personal data.

## 2. Authoritative Legal & Privacy Matrix

| Legal / Clinical Domain | Governing Authority | Core Operational Rule | Disclosure Threshold |
|---|---|---|---|
| **988 Universal Routing** | `[SRC-PL116-172]`, `[SRC-47CFR-52-200]` | Direct 3-digit `988` voice/text transmission with zero trunk prefix (`9-988`) barriers | Public access; no consent required to dial/text |
| **Student Records (FERPA)** | `[SRC-FERPA-99-36]` | Non-consensual PII disclosure permitted only for an *articulable and significant threat* under totality of circumstances | Appropriate parties whose knowledge is necessary to protect safety |
| **Clinical PHI (HIPAA)** | `[SRC-HIPAA-164-512J]` | Good-faith disclosure permitted to prevent/lessen a *serious and imminent threat* | Person(s) reasonably able to prevent or lessen threat; minimum necessary |
| **SUD Records (42 CFR Part 2)** | `[SRC-42CFR-2-51]` | Non-consensual disclosure permitted **solely to medical personnel** for a *bona fide medical emergency* | Strictly medical personnel (EMS/ED); never general non-medical admins |
| **Civil Rights & ADA/504** | `[SRC-DOJ-HHS-2023]` | Behavioral-health-led response, reasonable modifications, and effective communication access | Non-punitive parity; no exclusionary discipline for disability crisis |

## 3. Non-Discrimination & Behavioral-Health-First Mandate

1. **Behavioral Health Lead:** Crisis calls without an active weapon or imminent physical violence threat route to trained behavioral health clinicians or Mobile Crisis Teams rather than armed law enforcement (`[SRC-SAMHSA-2025]`, `[SRC-DOJ-HHS-2023]`).
2. **Effective Communication:** Staff must immediately offer ASL interpreters, Video Relay Service (VRS), real-time text/chat, or translated interpretation without delaying triage (`[SRC-DOJ-HHS-2023]`).
3. **Telephony Compliance:** IT/Telecom Operations must configure all Multi-Line Telephone Systems (MLTS) so dialing `988` connects directly to the 988 Suicide & Crisis Lifeline (`[SRC-47CFR-52-200]`).

## 4. Prohibited Practices & Boundary Rules

- **No Blanket Disclosures:** Routine or automatic notification of parents, supervisors, or academic deans without a documented case-by-case emergency determination is strictly prohibited (`[SRC-FERPA-99-36]`, `[SRC-HIPAA-164-512J]`).
- **No Part 2 Leakage:** Substance Use Disorder (SUD) treatment status or clinical details protected by 42 CFR Part 2 must never be shared with non-medical personnel under emergency exceptions (`[SRC-42CFR-2-51]`).
- **No Punitive Exclusion:** Individuals experiencing mental health distress shall not be subjected to automatic suspension, involuntary leave, or disciplinary sanctions solely due to crisis symptoms (`[SRC-DOJ-HHS-2023]`).

---

<a id="ch-02"></a>
# CH-02: Early Recognition, Intake & Validated Triage Screening

## 1. 24/7 Intake Channels & Accessibility

All points of entry—voice hotline, SMS/web chat, walk-in clinic desk, and peer referral—operate under a unified *no-wrong-door* intake standard (`[SRC-SAMHSA-2025]`).

- **Primary Owner:** First-Contact Intake Specialist (backup: On-Duty Triage Clinician)
- **Initial Response SLA:** `< 60 seconds` for live voice/chat; `< 5 minutes` for walk-in quiet-room seating.
- **Communication Access:** Offer TTY/VRS, ASL interpreter video link, multilingual interpretation, and low-sensory text intake at first greeting (`[SRC-DOJ-HHS-2023]`).

## 2. Validated Screening Protocol (C-SSRS Alignment)

Every individual presenting with emotional distress, behavioral health concerns, or self-harm indicators is screened using the validated Columbia-Suicide Severity Rating Scale (C-SSRS) triage sequence (`[SRC-TJC-NPSG-15]`, `[SRC-CSSRS-2011]`):

| Screening Prompt Domain | Assessment Focus | Tier Mapping |
|---|---|---|
| **1. Wish to be Dead (Passive)** | Thoughts of wishing not to wake up without active intent | Triggers full C-SSRS follow-up; baseline Tier 1–2 |
| **2. Active Suicidal Thoughts** | Non-specific thoughts of ending one's life | Escalate to Triage Clinician (`<= 10 min`) -> Tier 2 |
| **3. Method, Intent, or Plan** | Specific method considered, intent to act, or worked-out plan | Immediate Mobile Crisis / Clinical Escalation -> Tier 3 |
| **4. Preparatory Behavior / Imminent Action** | Recent attempt, active overdose, weapon/means in hand, farewell note | Immediate Life-Safety Activation (`< 2 min`) -> Tier 4 |

## 3. Immediate Red-Flag Triage Checklist

1. **Medical Instability:** Suspected overdose, acute intoxication with respiratory depression, or active self-injury triggers immediate 911 EMS activation alongside behavioral support (`[SRC-SAMHSA-2025]`).
2. **Weapon or Credible Violence Threat:** Only verified lethal weapon possession or imminent violence toward others triggers joint public-safety co-response (`[SRC-DOJ-HHS-2023]`).
3. **Environmental Safety Check:** For in-person walk-ins, move to a ligature-mitigated private consultation room per Joint Commission environmental standards (`[SRC-TJC-NPSG-15]`).

## 4. Intake Documentation & Consent Workflow

- Record presenting indicators, C-SSRS screening item responses, communication accommodations provided, and explicit consent status within 15 minutes of intake completion (`[SRC-TJC-NPSG-15]`).
- Clearly separate voluntary care referrals from statutory emergency exception determinations (`[SRC-SAMHSA-2025]`).

---

<a id="ch-03"></a>
# CH-03: Tiered Crisis Severity Classification & Escalation Matrix

## 1. Four-Tier Severity Classification Table

Crisis severity is classified deterministically from validated C-SSRS triage indicators and functional safety risk (`[SRC-CSSRS-2011]`, `[SRC-TJC-NPSG-15]`, `[SRC-SAMHSA-2025]`):

| Tier | Label | Clinical & Operational Indicators | SAMHSA Pillar Activated |
|---|---|---|---|
| **Tier 1** | **Low / Supportive Distress** | Acute stress, insomnia, panic, or passive distress; negative C-SSRS active ideation, plan, and intent | Someone to Contact (Peer / Counseling Referral) |
| **Tier 2** | **Moderate / Urgent Ideation** | Active suicidal ideation *without* specific plan, means, or imminent intent; receptive to safety planning | Someone to Contact + Urgent Clinical Evaluation |
| **Tier 3** | **High / Acute Crisis (MCT)** | Active suicidal ideation *with* plan or severe agitation/inability to maintain safety; no weapon/medical emergency | Someone to Respond (Mobile Crisis Team / 988 Warm Handoff) |
| **Tier 4** | **Imminent Life-Safety Emergency** | Active self-harm in progress, suspected overdose, imminent intent with lethal means, or medical instability | A Safe Place for Help + Immediate EMS (911) + Crisis Stabilization |

## 2. Escalation SLAs & Role Accountability Matrix

| Tier | Primary Owner | Backup Owner | Max Response SLA | Mandatory Action |
|---|---|---|---|---|
| **Tier 1** | Peer Navigator / Intake Specialist | Care Coordinator | `<= 30 min` referral | Grounding, resource linkage, strict confidentiality (`[SRC-FERPA-99-36]`) |
| **Tier 2** | Triage Clinician | On-Call Clinical Supervisor | `<= 15 min` clinician join | 6-step Safety Plan, same/next-day clinical appointment, 24h follow-up (`[SRC-TJC-NPSG-15]`) |
| **Tier 3** | Mobile Crisis Coordinator | Shift Supervisor | `<= 5 min` 988/MCT dispatch | Warm handoff to Mobile Crisis Team / 988 (`[SRC-PL116-172]`, `[SRC-SAMHSA-2025]`) |
| **Tier 4** | On-Call Clinical Supervisor | Crisis Response Director | `< 2 min` EMS activation | Continuous observation, 911 EMS dispatch, emergency privacy log (`[SRC-SAMHSA-2025]`) |

## 3. Mandatory Re-Tiering Triggers

- **Immediate Up-Tiering:** Any emergence of a specific plan, access to lethal means, refusal to remain in contact during active ideation, or physiological overdose symptoms immediately promotes the case to Tier 3 or Tier 4 (`[SRC-CSSRS-2011]`).
- **Supervisory Sign-Off for Down-Tiering:** Downgrading an incident from Tier 3/4 to Tier 2 requires documented clinical reassessment by the On-Call Clinical Supervisor (`[SRC-TJC-NPSG-15]`).

---

<a id="ch-04"></a>
# CH-04: De-Escalation, Collaborative Safety Planning & Least-Restrictive Care

## 1. Trauma-Informed De-Escalation Protocol

Staff apply non-coercive, trauma-informed verbal de-escalation as the primary intervention across all tiers (`[SRC-SAMHSA-2025]`, `[SRC-DOJ-HHS-2023]`):

- **Primary Owner:** Crisis Clinician (backup: Mobile Crisis Team Lead)
1. **Regulate Environment:** Reduce noise, bright lights, and crowding; position at eye level with unobstructed exit access.
2. **Validate & Pace:** Use calm, short sentences; acknowledge distress without arguing, lecturing, or threatening disciplinary action (`[SRC-DOJ-HHS-2023]`).
3. **Offer Choices:** Restore agency by offering concrete options (e.g., quiet room vs. outdoor bench, text vs. voice, trusted support person).

## 2. 6-Step Collaborative Safety Plan (Stanley-Brown SPI)

For all Tier 2 and stabilizing Tier 3/4 cases, clinicians collaboratively author a written 6-step Safety Plan (`[SRC-SPI-2012]`, `[SRC-TJC-NPSG-15]`):

1. **Step 1 — Warning Signs:** Personal thoughts, moods, or situations signaling a developing crisis.
2. **Step 2 — Internal Coping Strategies:** Self-directed grounding or distraction techniques usable without others.
3. **Step 3 — Social Contacts & Settings for Distraction:** Safe public places or peers that shift attention away from distress.
4. **Step 4 — Trusted Family/Friends for Crisis Help:** Specific people whom the individual consents to contact when coping strategies are insufficient.
5. **Step 5 — Professionals & Crisis Agencies:** Direct `988` Lifeline, local Mobile Crisis Team number, and on-call clinic contact.
6. **Step 6 — Making the Environment Safe:** Collaborative reduction of access to lethal means (medications, firearms, sharp objects).

## 3. Lethal Means Counseling & Least-Restrictive Standard

- **Ban on No-Suicide Contracts:** Coercive verbal or written "no-suicide contracts" are strictly prohibited because they lack clinical efficacy and create false reassurance (`[SRC-SPI-2012]`).
- **Least-Restrictive Setting:** Prioritize voluntary outpatient stabilization, peer respite, and Mobile Crisis Team support over involuntary transport or emergency department boarding whenever safe (`[SRC-SAMHSA-2025]`).
- **Police Non-Default Rule:** Law enforcement shall not be dispatched for routine mental health welfare checks unless a credible weapon or imminent violence threat exists (`[SRC-DOJ-HHS-2023]`).

---

<a id="ch-05"></a>
# CH-05: Emergency Disclosures, Warm Handoffs & 988 / Mobile Crisis / EMS Coordination

## 1. Statutory Emergency Disclosure Decision Gate

Non-consensual disclosures are permitted **only** when a specific statutory exception is satisfied and documented (`[SRC-FERPA-99-36]`, `[SRC-HIPAA-164-512J]`, `[SRC-42CFR-2-51]`):

| Record Type | Governing Rule | Legal Threshold | Permitted Recipients |
|---|---|---|---|
| **Education Record** | `[SRC-FERPA-99-36]` | Articulable and significant threat under totality of circumstances (§ 99.36(c)) | Appropriate parties whose knowledge is necessary to protect safety (§ 99.36(a)) |
| **General Clinical PHI** | `[SRC-HIPAA-164-512J]` | Good-faith belief necessary to prevent/lessen serious & imminent threat (§ 164.512(j)(1)) | Persons reasonably able to prevent/lessen threat; minimum necessary |
| **SUD Treatment Record** | `[SRC-42CFR-2-51]` | Bona fide medical emergency where prior written consent cannot be obtained (§ 2.51(a)(1)) | **Medical personnel ONLY** (EMS, ED physicians/nurses) |

## 2. 988 Lifeline & Mobile Crisis Team Warm Handoff Protocol

- **Primary Owner:** Dispatch Liaison (backup: On-Call Clinical Supervisor)
1. **Direct 988 Access:** Verify direct 3-digit `988` dialing/texting works with zero prefix (`[SRC-PL116-172]`, `[SRC-47CFR-52-200]`).
2. **Warm Transfer Standard:** Never drop a Tier 2–4 caller with a phone number alone. Place a three-way call or live Mobile Crisis Team handoff, summarize minimum-necessary safety context, and stay connected until the receiving specialist confirms custody (`[SRC-SAMHSA-2025]`).
3. **Accessibility Continuity:** Pass interpreter/ASL/VRS requirements explicitly during warm handoff (`[SRC-DOJ-HHS-2023]`).

## 3. 42 CFR Part 2 SUD Medical Emergency Rule

- When an individual enrolled in a Part 2 SUD program experiences an overdose or life-threatening crisis and cannot consent, staff may disclose substance ingestion and clinical stabilization data **exclusively to EMS/ED medical personnel** (`[SRC-42CFR-2-51]`).
- Non-medical officials (e.g., housing deans, HR managers, or non-medical campus administrators) requesting Part 2 clinical records **must be denied** under § 2.51(a)(1), even during an active emergency; coordinate physical scene safety without releasing protected SUD treatment records (`[SRC-42CFR-2-51]`).

## 4. Emergency Contact & EMS Coordination Checklist

- Confirm exact street address, building entrance, floor/room, and staging escort for EMS/MCT.
- Share only minimum-necessary facts required for immediate clinical stabilization (`[SRC-HIPAA-164-512J]`).
- Trigger mandatory post-handoff disclosure logging in Chapter 7 within 30 minutes (`[SRC-42CFR-2-51]`, `[SRC-FERPA-99-36]`).

---

<a id="ch-06"></a>
# CH-06: Stabilization, Safe Transitions, Discharge & Follow-Up Continuity

## 1. Warm Discharge & Crisis Stabilization Handoff

Transition from a crisis stabilization center or hospital emergency department represents a high-risk clinical window requiring proactive continuity (`[SRC-SAMHSA-2025]`, `[SRC-TJC-NPSG-15]`):

- **Primary Owner:** Care Transition Coordinator (backup: Case Manager)
- **Pre-Discharge Bridge:** Receive discharge summary, updated 6-step Stanley-Brown Safety Plan (`[SRC-SPI-2012]`), and scheduled outpatient appointment before the individual leaves the facility (`[SRC-TJC-NPSG-15]`).

## 2. 24-Hour, 72-Hour & 7-Day Continuity Cadence

| Checkpoint | Timing Window | Responsible Role | Required Actions |
|---|---|---|---|
| **Check-In 1** | `<= 24 hours` post-discharge/resolution | Care Transition Coordinator | Confirm safe arrival, review Safety Plan steps 1–6, verify medication/crisis line access (`[SRC-TJC-NPSG-15]`) |
| **Check-In 2** | `<= 72 hours` | Case Manager | Confirm attendance at bridge appointment, screen for renewed distress (`[SRC-SAMHSA-2025]`) |
| **Check-In 3** | `Day 7` | Case Manager / Peer Support | Verify ongoing outpatient linkage, social support, and accommodation stability (`[SRC-SPI-2012]`) |

## 3. Non-Punitive Re-Entry & Reasonable Accommodations

1. **Zero Punitive Barriers:** Individuals returning after a mental health crisis shall not be placed on automatic involuntary leave, academic probation, or disciplinary hold solely for seeking or receiving crisis care (`[SRC-DOJ-HHS-2023]`).
2. **Minimum-Necessary Accommodation Coordination:** With individual consent, the Accommodation Liaison coordinates flexible exam/shift extensions without disclosing clinical diagnoses (`[SRC-DOJ-HHS-2023]`).
3. **Peer Support Option:** Offer voluntary peer navigator check-ins alongside clinical follow-up (`[SRC-SAMHSA-2025]`).

---

<a id="ch-07"></a>
# CH-07: Responder Safety, Postvention, Documentation & Audit Trail

## 1. Mandatory Emergency Disclosure Audit Log Schema

Whenever any non-consensual emergency disclosure occurs, the discloser and Privacy Officer must complete an immutable audit entry within 30 minutes (`[SRC-FERPA-99-36]`, `[SRC-HIPAA-164-512J]`, `[SRC-42CFR-2-51]`):

| Required Audit Field | FERPA (`§ 99.36`) | HIPAA (`§ 164.512(j)`) | 42 CFR Part 2 (`§ 2.51(c)`) |
|---|---|---|---|
| **Date & Exact Timestamp** | Required | Required | **Mandatory (`§ 2.51(c)(3)`)** |
| **Disclosing Staff Name & Role** | Required | Required | **Mandatory (`§ 2.51(c)(2)`)** |
| **Recipient Name & Institution** | Appropriate party identity | Threat-mitigating recipient | **Mandatory medical personnel & institution (`§ 2.51(c)(1)`)** |
| **Articulable Threat / Emergency Nature** | Articulable & significant threat facts (`§ 99.36(c)–(d)`) | Good-faith serious & imminent basis (`§ 164.512(j)(4)`) | **Mandatory nature of medical emergency (`§ 2.51(c)(4)`)** |
| **Scope Disclosed (Minimum Necessary)** | Specific PII items shared | Minimum-necessary PHI scope | Medical emergency data only |

## 2. Incident Record Retention & Synthetic Training Data Policy

- **Primary Owner:** Documentation & Audit Lead (backup: Shift Supervisor)
- **Access Segregation:** Clinical crisis logs and Part 2 emergency disclosures are stored in role-restricted clinical repositories separate from general academic or HR disciplinary files (`[SRC-FERPA-99-36]`, `[SRC-42CFR-2-51]`).
- **Synthetic-Only AI/Training Policy:** Real student, patient, or personal records must **never** be entered into LLM prompts, QA fixtures, or tabletop drill scenarios. All simulations must carry an explicit synthetic marker (`SYNTHETIC_SCENARIO_NO_REAL_PII`).

## 3. Responder Safety & Postvention Support Protocol

1. **Immediate Shift Defusing:** After any Tier 3–4 response or fatal/near-fatal event, the Shift Supervisor conducts a 15-minute operational check-in and rotates the responder off active hotline duty for at least 60 minutes.
2. **Postvention & Peer Support:** Offer confidential Employee Assistance Program (EAP) / peer debriefing within 24 hours and structured community postvention outreach when needed.

---

<a id="ch-08"></a>
# CH-08: Continuous Quality Improvement, Tabletop Drills & SOP Governance

## 1. Quality Assurance Metrics & Thresholds

Continuous quality improvement (CQI) monitoring is mandated to verify clinical effectiveness and regulatory compliance (`[SRC-TJC-NPSG-15]`, `[SRC-SAMHSA-2025]`):

| KPI Metric | Target Threshold | Measurement Cadence | Owner |
|---|---|---|---|
| **Live Voice/Chat Answer Time** | `<= 60 sec` (95th percentile) | Weekly | Quality Improvement Lead |
| **Tier 4 EMS Activation SLA** | `< 2 min` (100% compliance) | Per incident + Monthly | Crisis Response Director |
| **24-Hour Post-Crisis Follow-Up Completion** | `>= 98%` | Monthly | Care Transition Coordinator |
| **Direct 988 MLTS Dialing Pass Rate** | `100%` (zero prefix failure) | Quarterly | Telecom & QA Lead (`[SRC-47CFR-52-200]`) |
| **SOP Rubric Quality Score** | `>= 80/100` (all dims `>= 75`) | Per SOP release | Pipeline Governance Board |

## 2. Quarterly Synthetic Scenario Drill Protocol

- **Primary Owner:** Training Officer (backup: Quality Improvement Lead)
- Run at least 6 synthetic tabletop drills quarterly covering Tiers 1–4, ASL/accessibility intake, 42 CFR Part 2 medical emergency denial to non-medical staff, and post-discharge re-entry (`[SRC-TJC-NPSG-15]`, `[SRC-SAMHSA-2025]`).
- Any detected SOP gap generates a Corrective Action Plan (CAP) assigned an owner and 14-day remediation deadline.

## 3. Telephony Verification & Annual Policy Review Cycle

1. **Quarterly 988 Trunk Audit:** Test direct 3-digit `988` calling across every campus/clinic PBX/MLTS extension (`[SRC-47CFR-52-200]`). Any failure opens a Priority-1 infrastructure ticket with interim signage within 2 hours.
2. **Annual Governance Review:** The Crisis Response Director, Privacy Officer, and Clinical Lead review all 8 chapters annually against updated SAMHSA, Joint Commission, and federal regulatory notices (`[SRC-SAMHSA-2025]`, `[SRC-TJC-NPSG-15]`).

---

<a id="authoritative-bibliography"></a>
# Authoritative Legal, Regulatory & Clinical Bibliography

| Source ID | Authority & Title | Date | Provision / Page | Official URL |
|---|---|---|---|---|
| `SRC-SAMHSA-2025` | Substance Abuse and Mental Health Services Administration (SAMHSA), U.S. Department of Health and Human Services — *2025 National Guidelines for a Behavioral Health Coordinated System of Crisis Care* | 2025-01-15 | Publication No. PEP24-01-037; Core Crisis System Pillars (Someone to Contact, Someone to Respond, A Safe Place for Help) & Companion Model Definitions | https://www.samhsa.gov/mental-health/national-behavioral-health-crisis-care |
| `SRC-DOJ-HHS-2023` | U.S. Department of Justice (DOJ) & U.S. Department of Health and Human Services (HHS), pursuant to EO 14074 Sec. 14(a) — *DOJ and HHS Guidance for Emergency Responses to People with Behavioral Health or Other Disabilities* | 2023-05-23 | Section 14(a) Final Guidance; ADA Title II (28 CFR § 35.130) & Section 504 Non-Discrimination Principles | https://www.justice.gov/d9/2023-05/Sec.%2014%28a%29%20-%20DOJ%20and%20HHS%20Guidance%20on%20Emergency%20Responses%20to%20Individuals%20with%20Behavioral%20Health%20or%20Other%20Disabilities_FINAL.pdf |
| `SRC-PL116-172` | U.S. Congress — *National Suicide Hotline Designation Act of 2020* | 2020-10-17 | Public Law 116-172, 134 Stat. 832 (enacted Oct. 17, 2020) | https://www.congress.gov/bill/116th-congress/senate-bill/2661 |
| `SRC-47CFR-52-200` | Federal Communications Commission (FCC), Title 47 CFR Part 52, Subpart E — *Designation of 988 for a National Suicide Prevention and Mental Health Crisis Hotline* | 2022-07-16 | 47 CFR § 52.200(a)–(e) (eCFR Current) | https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-52/subpart-E/section-52.200 |
| `SRC-FERPA-99-36` | U.S. Department of Education, Title 34 CFR Part 99, Subpart D — *Family Educational Rights and Privacy Act (FERPA) — Health or Safety Emergency Exception* | 2008-12-09 | 34 CFR § 99.36(a)–(d) (implementing 20 U.S.C. § 1232g) | https://www.ecfr.gov/current/title-34/subtitle-A/part-99/subpart-D/section-99.36 |
| `SRC-HIPAA-164-512J` | U.S. Department of Health and Human Services (HHS), Title 45 CFR Part 164, Subpart E — *HIPAA Privacy Rule — Uses and Disclosures to Avert a Serious Threat to Health or Safety* | 2013-01-25 | 45 CFR § 164.512(j)(1)(i) & § 164.512(j)(4) | https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-E/section-164.512 |
| `SRC-42CFR-2-51` | SAMHSA / HHS, Title 42 CFR Part 2, Subpart D — *Confidentiality of Substance Use Disorder Patient Records — Medical Emergencies* | 2024-02-16 | 42 CFR § 2.51(a)–(c) | https://www.ecfr.gov/current/title-42/chapter-I/subchapter-A/part-2/subpart-D/section-2.51 |
| `SRC-TJC-NPSG-15` | The Joint Commission — *National Patient Safety Goal NPSG.15.01.01 — Reduce the Risk for Suicide* | 2019-07-01 | NPSG.15.01.01, Elements of Performance (EP) 1–7 | https://www.jointcommission.org/standards/national-patient-safety-goals/ |
| `SRC-CSSRS-2011` | Posner, K., Brown, G. K., Stanley, B., et al. — American Journal of Psychiatry — *The Columbia-Suicide Severity Rating Scale (C-SSRS): Initial Validity and Internal Consistency Findings* | 2011-12-01 | Am J Psychiatry 2011; 168(12):1266–1277 (Triage Screening & Ideation/Behavior Subscales) | https://doi.org/10.1176/appi.ajp.2011.10111704 |
| `SRC-SPI-2012` | Stanley, B., & Brown, G. K. (Cognitive and Behavioral Practice; U.S. Dept. of Veterans Affairs SPI Manual 2021) — *Safety Planning Intervention: A Brief Intervention to Mitigate Suicide Risk* | 2012-05-01 | Cognitive and Behavioral Practice, 19(2), pp. 256–264, 6-Step Safety Plan Protocol | https://doi.org/10.1016/j.cbpra.2011.01.001 |
