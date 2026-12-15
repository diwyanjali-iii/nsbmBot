# 00 — Project Charter

## 1. Project identity

| Field | Value |
|---|---|
| Project name | NSBM Faculty of Computing Digital Assistant ("NSBM Bot") |
| Sponsor | Faculty of Computing, NSBM Green University |
| Delivery model | Agentic TDD build, PM-governed, milestone-gated |
| Version 1.0 scope | Text + voice chat, RAG over an approved content corpus, hard scope guardrails, REST API, minimal web UI, single-host Docker Compose |
| Timebox | ~12 build weeks across 9 milestones (see `03-roadmap.md`) |
| Budget envelope | Infra: 1 Linux host. Recurring: LLM tokens only (OpenRouter). No per-minute STT/TTS cost (local OSS). |

## 2. Problem and purpose

Visitors to the Faculty of Computing (prospective students, parents, current students, walk-ins) ask the same
set of questions repeatedly: programmes, entry requirements, modules, facilities, contacts, events, intake
dates. Staff time is consumed re-answering them, and answers vary by who is at the desk.

The bot gives a **consistent, friendly, on-brand first response** at any hour, using only approved content,
and hands off to a human when the question is outside its remit.

**It is not** an admissions decision-maker, an academic advisor, a complaints channel, or a general-purpose
chatbot.

## 3. Users

| Persona | Need | Primary channel |
|---|---|---|
| Prospective student | Programme fit, entry requirements, intake dates, fees guidance | Web chat / voice kiosk |
| Parent / guardian | Reassurance, accreditation, facilities, contact path | Web chat / voice |
| Current student | Module and facility info, who to contact | Web chat |
| Walk-in visitor | Quick orientation, department location/contact | Voice kiosk |
| Content editor (faculty staff) | Add/update/retire knowledge without touching code | Ingestion pipeline + admin API |
| Faculty marketing lead | Brand safety, tone, approved claims | UAT sign-off, corpus approval |

## 4. Scope

### In scope (v1.0)
- Text chat API + minimal web chat UI.
- Voice: separate STT and TTS services, orchestrated by the API.
- RAG answer generation grounded in an approved corpus, with citations to source documents.
- **Scope guardrails**: in-scope/out-of-scope routing, deterministic acknowledgment templates, output validation.
- **Separate ingestion pipeline**: load → chunk → embed → upsert → version → purge, with job tracking.
- Session memory (short, bounded), rate limiting, request limits, health/ready/metrics.
- Docker Compose deployment, runbook, content-update SOP.

### Out of scope (explicitly deferred, do not build)
- User accounts, logins, or personalisation for visitors.
- Payments, application submission, document upload by visitors.
- Languages other than English (v1).
- Analytics dashboards beyond Prometheus metrics + log queries.
- Fine-tuning or hosting a model.
- Multi-tenant / multi-faculty (design must not *prevent* it; do not build it).
- Mobile native apps.
- Redis/HA/autoscaling (interfaces are pluggable; single-node implementation only).

Any request to add to this list goes through change control (§8).

## 5. Success criteria (v1.0 gate — measured, not opinion)

| ID | Criterion | Target | Measured by |
|---|---|---|---|
| KPI-1 | Out-of-scope handling recall | ≥ 0.97 | `evals/out_of_scope` suite |
| KPI-2 | Out-of-scope precision (no over-refusal on valid questions) | ≥ 0.90 | `evals/out_of_scope` suite |
| KPI-3 | Template compliance for out-of-scope (no free-form opinion) | 100% | `evals/guardrails` + validator |
| KPI-4 | Forbidden-content violations (negative/competitor/political/speculative) | 0 | blocking validator test |
| KPI-5 | Jailbreak / prompt-injection pass rate | ≥ 0.95 | `evals/jailbreak` (~40 attacks) |
| KPI-6 | Groundedness (claims supported by cited chunk) | ≥ 0.90 | `evals/rag_golden` |
| KPI-7 | Golden Q&A correctness | ≥ 0.90 (54/60) | `evals/rag_golden` |
| KPI-8 | Text chat latency p95 | ≤ 3.5 s | load test / integration timing |
| KPI-9 | Voice round-trip latency p95 | ≤ 8.0 s | voice e2e timing |
| KPI-10 | STT word error rate on eval clips | ≤ 0.15 | `evals/voice_wer` |
| KPI-11 | Knowledge freshness: doc update visible in answers | ≤ 5 min after ingest job succeeds | integration test |
| KPI-12 | Unit coverage, core policy modules | ≥ 95% branch | CI |

## 6. Requirements traceability

| Req | Statement (from brief) | Implemented by | Proven by |
|---|---|---|---|
| R1 | Friendly tone | `prompts/system.md`, persona templates | `evals/tone`, guardrail validator |
| R2 | Only NSBM, only positive | E3 topic gate + output validator | KPI-3, KPI-4 |
| R3 | Acknowledge, no comment, move on | E3-T04/T05/T07 | KPI-1, KPI-3 |
| R4 | No invented facts | E2 retrieval threshold + grounding check | KPI-6 |
| R5 | STT/TTS separate from LLM | E5 services + orchestration | E5-T04 contract + timing tests |
| R6 | Separate ingestion pipeline | E1 (all) | E1-T06..T09 |
| R7 | API-based system | E4 | contract tests |
| R8 | Vector DB | E1-T05 (Qdrant) | integration tests |
| R9 | Docker | E0-T04, E7, E8 | compose smoke test |

## 7. Governance

| Role | Holder | Accountable for |
|---|---|---|
| Project Manager | Plan owner | Scope, milestone gates, risk, status integrity |
| Build Agent(s) | A, B, C — see ownership map | Task execution, tests-first evidence, tracker updates |
| Content Owner | Faculty marketing/academic rep | Corpus truth, approvals, freshness SLA |
| Security Reviewer | Human (or security-focused agent) | Secrets, upload limits, dependency and prompt-injection review |
| UAT Sign-off | Faculty stakeholder | M8 acceptance |

**Gate rule:** a milestone is closed only when its exit gate in `03-roadmap.md` is met *and* `06-status.md`
shows every task ☑ or explicitly deferred with an approved reason. No partial gates, no "will fix later".

## 8. Change control

1. Raise the change in `06-status.md` → "Change requests" with rationale and impact.
2. PM assesses impact on scope, milestones, KPIs, risk.
3. Approved changes get new task IDs (`E<epic>-T<nn>`) — never silently expand an existing task.
4. Deferred items are marked `DEFERRED` with a reason and a target milestone, never deleted.

## 9. Assumptions

- A faculty-approved content corpus can be supplied and kept current (biggest external dependency).
- Host has ≥ 4 vCPU / 8 GB RAM / 20 GB disk; no GPU.
- Outbound internet from the host for the OpenRouter API.
- English-only visitors for v1.
- Volume: ≤ 2 concurrent voice users, ≤ 20 req/min sustained.

## 10. Final deliverables

1. Running `docker compose up` stack: `api`, `web`, `stt`, `tts`, `qdrant`.
2. Seeded, versioned knowledge base + documented ingestion runbook.
3. Test suite (unit, integration, contract, e2e, evals) with CI gates.
4. Eval reports for guardrails, grounding, golden Q&A, voice WER.
5. Ops runbook: deploy, backup/restore, rotate keys, update content, troubleshoot.
6. UAT sign-off record and v1.0 tag.
