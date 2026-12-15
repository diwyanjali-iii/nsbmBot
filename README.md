# NSBM Faculty of Computing Bot — Project Plan Pack

**Version:** 1.0 · **Status:** Baselined · **Date:** 2026-12-15
**Owner:** Project Manager · **Delivery:** Build agents (TDD) · **Target:** v1.0 single-host deployment

---

## 1. What this pack is

This is the complete planning and execution pack for the NSBM Faculty of Computing Bot. It is written to be
used *during* the build, not just before it. Every task is defined as a **test-first unit of work** with an
explicit RED step (the failing test), GREEN step (minimum implementation), and acceptance criteria, so an
agent can always answer two questions without asking anyone:

1. *What has been done?* → `06-status.md` (single source of truth for status)
2. *What is left?* → `06-status.md` "Next up" queue + `04-backlog.md` detail

## 2. Document map

| File | Purpose | Read when |
|---|---|---|
| `00-charter.md` | Why, for whom, scope in/out, success KPIs, stakeholders, governance | Start of project / scope disputes |
| `01-architecture.md` | System design, services, API contract, data model, guardrail pipeline, ADRs | Before writing any code |
| `02-test-strategy.md` | TDD protocol, test layers, LLM determinism, eval suites, coverage + CI gates, Definition of Done | Every task, every day |
| `03-roadmap.md` | Milestones M0–M8, exit gates, dates, critical path, parallel tracks | Sprint planning |
| `04-backlog.md` | Epics → tasks with RED/GREEN/acceptance, estimates, dependencies | Picking up work |
| `05-agent-workflow.md` | Task lifecycle, WIP limits, branch/commit/PR rules, evidence, blocked protocol, file ownership | First 10 minutes of any session |
| `06-status.md` | **Live ledger.** Milestone progress, task checkboxes, progress log, blockers, metrics | Before and after every task |
| `07-risk-register.md` | Risks, mitigations, triggers + decision log | Weekly review |

## 3. Locked technical decisions

| Area | Decision | Why |
|---|---|---|
| Chat LLM | OpenRouter (OpenAI-compatible) behind an `LLMProvider` port | Brief requirement; provider swap stays cheap |
| Embeddings | `EmbeddingProvider` port, default local `fastembed` (bge-small-en) | OpenRouter is not an embeddings API; local embeddings are free, offline, deterministic in CI |
| Vector DB | Qdrant (Docker), payload indexes on metadata | Filtering by faculty/doc_type/version is required for safe re-ingestion |
| Backend | Python 3.12 · FastAPI · Pydantic v2 · `uv` | Matches brief; typed contracts; fast CI |
| STT | `faster-whisper` (CPU, int8, `small`/`base`) as its own service | No per-minute cost, offline, testable with recorded clips |
| TTS | `Piper` as its own service | Fast CPU synthesis, deterministic output for snapshot tests |
| Deployment | Single-host `docker-compose` (`dev` + `prod` profiles) | Reproducible; same images in CI and on the box |
| Client | Minimal static web chat UI + REST API | Brief says API-first; UI exists to demo and e2e-test |

## 4. How an agent starts a session (30 seconds)

```
1. Read 05-agent-workflow.md §2 (task selection).
2. Open 06-status.md. Pick the first ☐ task whose deps are all ☑.
3. Open 04-backlog.md for that task ID. Read RED → GREEN → "Done when".
4. Write the failing test. Run it. Confirm it fails for the right reason.
5. Implement the minimum. Green. Refactor. Commit in two commits (test, then impl).
6. Tick the box in 06-status.md, append one line to the progress log.
```

## 5. Where these files will live in the repo

On switch to a build agent, copy this pack to `nsbmBot/docs/plan/` and keep `nsbmBot/docs/plan/06-status.md`
as the working ledger. Do not fork status into a second file — one ledger only.

## 6. Non-negotiables (from the brief, restated as rules)

- **R1** Friendly, professional, welcoming tone at all times.
- **R2** Only discusses NSBM and only its positive, verifiable aspects.
- **R3** Anything else: acknowledge briefly, give **no comment**, no opinion, no analysis — then redirect.
- **R4** Never invent facts. If it is not in the knowledge base, say so and route to a human contact.
- **R5** Voice = separate STT request and separate TTS request; the LLM never sees audio.
- **R6** Knowledge updates are a **separate pipeline**, not a chat-side feature.
