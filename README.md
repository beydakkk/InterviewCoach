<div align="center">

# 🎙️ InterviewCoach

**Practice IT & AI interview questions out loud. Get graded like it's the real thing.**

[![CI](https://github.com/beydakkk/InterviewCoach/actions/workflows/ci.yml/badge.svg)](https://github.com/beydakkk/InterviewCoach/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/beydakkk/InterviewCoach/branch/main/graph/badge.svg)](https://codecov.io/gh/beydakkk/InterviewCoach)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

_Live demo and demo GIF arrive with v0.7.0._

</div>

InterviewCoach is a full-stack AI application for rehearsing technical interviews by voice.
You record a spoken answer in the browser. An asynchronous pipeline transcribes it with
Whisper (word-level timestamps), measures delivery (pace, filler words, pauses, lexical
diversity) deterministically in Python, and grades the content with an LLM against
per-question key points and a category-specific rubric. The LLM's output is validated with
Pydantic. You get a scored report with concrete improvements and a model answer, and a
dashboard that tracks your progress.

## Architecture

```mermaid
flowchart LR
    B[Browser<br/>Next.js] -- "/api/* (same-origin)" --> A[FastAPI]
    A --> PG[(PostgreSQL)]
    A --> R[(Redis)]
    A --> S[(S3 · MinIO/R2)]
    R --> W[ARQ worker]
    W --> STT[STT: faster-whisper / hosted Whisper]
    W --> LLM[LLM: Claude / OpenAI]
    W --> PG
```

Full design (ER diagram, API, pipeline sequence, decision log): [`docs/architecture.md`](docs/architecture.md).

## Tech stack

| Layer    | Choice                                                         |
| -------- | -------------------------------------------------------------- |
| Frontend | Next.js 15 (App Router), TypeScript, Tailwind v4, shadcn/ui, TanStack Query, Recharts |
| Backend  | FastAPI, Python 3.12, Pydantic v2, SQLAlchemy 2 (async), Alembic, PostgreSQL |
| Jobs     | Redis + ARQ                                                    |
| Storage  | S3-compatible: MinIO (local), Cloudflare R2 (prod)             |
| AI       | faster-whisper / hosted Whisper behind `STTProvider`; Claude / OpenAI behind `LLMProvider` |
| Quality  | pytest, Ruff, mypy (strict), ESLint, Prettier, Playwright, pre-commit, GitHub Actions |
| Deploy   | Vercel (frontend), Fly.io (API + worker)                       |

## Run locally

```bash
git clone https://github.com/beydakkk/InterviewCoach.git && cd InterviewCoach
docker compose up --build
# → http://localhost:3000   ·   API docs: http://localhost:8000/api/v1/docs
```

For development without Docker: `make setup`, then `make check`. Run `make help` to list
every command.

## Roadmap

- [x] **M1** Scaffolding, Docker Compose, CI, pre-commit (`v0.1.0`)
- [ ] **M2** Question bank (8 categories × ~10 questions) and browsing
- [ ] **M3** Browser recording (waveform, timer, re-record) and upload
- [ ] **M4** Transcription and delivery metrics
- [ ] **M5** LLM grading and results page
- [ ] **M6** Auth (email, GitHub, guest) and progress dashboard
- [ ] **M7** Evals, polish, README, deployment

Stretch goals: AI follow-up questions, text-to-speech, video mode, company packs, i18n.

## License

[MIT](LICENSE)
