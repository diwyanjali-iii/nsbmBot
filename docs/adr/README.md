# Architecture Decision Records (ADRs)

| ADR | Decision | Consequence |
|---|---|---|
| ADR-001 | OpenRouter for chat completions behind `LLMProvider` | Provider swap is one adapter |
| ADR-002 | Local `fastembed` (`BAAI/bge-small-en-v1.5`) for embeddings | Free/offline; 384-dim; no OpenRouter embedding dependency |
| ADR-003 | Qdrant with payload indexing | Metadata-aware retrieval + safe versioning |
| ADR-004 | Deterministic router before LLM | Hard rules are testable; saves tokens |
| ADR-005 | `faster-whisper` + `Piper` as separate HTTP services | Independent scaling/testing; CPU-only viable |
| ADR-006 | Monorepo with `shared` package | Contract drift caught at type-check time |
| ADR-007 | In-memory session store for v1 | Simplicity; Redis deferred, interface ready |
| ADR-008 | OpenAPI snapshot + contract tests | Breaking API changes fail CI |
| ADR-009 | Eval suites as CI gates | Quality is enforced, not asserted |
| ADR-010 | Docker Compose over Kubernetes | Single host, two profiles (`dev`, `prod`), no cluster overhead |
