# Architecture

Status: **approved** (2026-11-30). Implementation tracked per milestone, see the roadmap in the
root README.

## System overview

```mermaid
flowchart LR
    B[Browser<br/>Next.js on Vercel] -- "/api/* (rewrite, same-origin)" --> A[FastAPI<br/>Fly.io · app]
    A --> PG[(PostgreSQL)]
    A --> R[(Redis<br/>queue · rate limits · quota)]
    A --> S[(S3 storage<br/>MinIO / Cloudflare R2)]
    R --> W[ARQ worker<br/>Fly.io · worker]
    W --> S
    W --> PG
    W --> STT[STTProvider<br/>faster-whisper · hosted Whisper]
    W --> LLM[LLMProvider<br/>Claude · OpenAI]
```

## Backend layering

`api/` routers (HTTP only) → `services/` (business rules, raise `AppError`) → `repositories/`
(SQLAlchemy only). External systems sit behind interfaces in `providers/` and are injected
with FastAPI dependencies, so every test can swap in a fake.

## Database schema

```mermaid
erDiagram
    USERS ||--o{ ATTEMPTS : makes
    USERS ||--o{ MOCK_SESSIONS : runs
    CATEGORIES ||--o{ QUESTIONS : contains
    QUESTIONS ||--o{ ATTEMPTS : answered_by
    MOCK_SESSIONS ||--o{ ATTEMPTS : groups
    ATTEMPTS ||--o| TRANSCRIPTS : has
    ATTEMPTS ||--o| DELIVERY_METRICS : has
    ATTEMPTS ||--o| EVALUATIONS : has

    USERS {
        uuid id PK
        string email UK
        string password_hash "nullable (OAuth users)"
        bigint github_id UK "nullable"
        string display_name
        bool is_guest
        timestamptz created_at
    }
    CATEGORIES {
        int id PK
        string slug UK
        string name
        string rubric_key
    }
    QUESTIONS {
        uuid id PK
        string slug UK
        int category_id FK
        string title
        text body
        enum difficulty "easy|medium|hard"
        jsonb key_points
        text ideal_outline "nullable"
        bool is_active
    }
    MOCK_SESSIONS {
        uuid id PK
        uuid user_id FK
        jsonb question_ids
        int think_time_s
        timestamptz started_at
        timestamptz completed_at
    }
    ATTEMPTS {
        uuid id PK
        uuid user_id FK
        uuid question_id FK
        uuid mock_session_id FK "nullable"
        enum status "queued|transcribing|analyzing|grading|completed|failed"
        string audio_key "nullable after deletion"
        string audio_mime
        int audio_bytes
        float audio_duration_s
        string error_code "nullable"
        timestamptz created_at
        timestamptz completed_at
        timestamptz audio_expires_at
    }
    TRANSCRIPTS {
        uuid attempt_id PK
        text text
        jsonb words "[{w,start,end,p}]"
        string language
        string stt_provider
        string stt_model
    }
    DELIVERY_METRICS {
        uuid attempt_id PK
        float wpm
        int filler_count
        float filler_rate
        int long_pause_count
        float pause_ratio
        float duration_s
        float lexical_diversity
        jsonb filler_spans
    }
    EVALUATIONS {
        uuid attempt_id PK
        float accuracy
        float completeness
        float structure
        float relevance
        float fluency "computed"
        float overall "weighted, computed"
        jsonb justifications
        jsonb key_points_hit
        jsonb key_points_missed
        jsonb strengths
        jsonb improvements
        text model_answer
        string llm_provider
        string llm_model
        string prompt_version
        int repair_attempts
        int latency_ms
        jsonb token_usage
    }
```

Scores are typed columns (not one JSON blob) so dashboard trends and "weakest category" are
plain SQL aggregates. The daily quota is a Redis counter; `attempts.created_at` is the audit
trail.

## API (`/api/v1`)

| Area      | Endpoints                                                                                                                                  |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Auth      | `POST /auth/register` `POST /auth/login` `POST /auth/logout` `POST /auth/refresh` `GET /auth/github/login` `GET /auth/github/callback` `POST /auth/guest` |
| Users     | `GET /users/me` `DELETE /users/me`                                                                                                          |
| Questions | `GET /categories` `GET /questions?category=&difficulty=&q=&page=` `GET /questions/random` `GET /questions/{id}`                              |
| Mock      | `POST /mock-sessions` `GET /mock-sessions/{id}` `POST /mock-sessions/{id}/complete`                                                          |
| Attempts  | `POST /attempts` (202) `GET /attempts/{id}` `GET /attempts/{id}/events` (SSE, optional) `GET /attempts` `GET /attempts/{id}/audio` `DELETE /attempts/{id}/audio` `DELETE /attempts/{id}` |
| Stats     | `GET /me/stats/summary` `GET /me/stats/trends` `GET /me/stats/categories` `GET /me/quota`                                                   |
| Ops       | `GET /healthz` `GET /readyz` (root, not versioned)                                                                                          |

Errors always use `{"error": {"code", "message", "details"}}`.

## Evaluation pipeline

```mermaid
sequenceDiagram
    autonumber
    actor U as Browser
    participant API as FastAPI
    participant R as Redis
    participant S as S3
    participant DB as Postgres
    participant W as ARQ Worker
    participant STT as STTProvider
    participant LLM as LLMProvider

    U->>API: POST /attempts (audio, question_id)
    API->>R: rate limit + INCR quota:{user}:{date}
    alt over quota / too large
        API-->>U: 429 / 413
    end
    API->>S: put audio/{user}/{attempt}.webm
    API->>DB: INSERT attempt (queued, expires_at)
    API->>R: enqueue evaluate_attempt
    API-->>U: 202 {attempt_id}
    loop poll until completed/failed
        U->>API: GET /attempts/{id}
    end
    R->>W: job
    W->>S: get audio
    W->>W: ffmpeg → 16 kHz mono wav
    W->>STT: transcribe(word timestamps)
    alt STT error
        W->>W: retry ×2 with backoff, else failed + refund quota
    end
    W->>W: delivery metrics (pure Python)
    W->>LLM: grade(question, key points, rubric, transcript) → JSON schema
    alt invalid JSON / schema
        W->>LLM: repair prompt with validation errors (max 1)
    end
    W->>W: fluency = f(metrics), overall = Σ wᵢ·scoreᵢ
    W->>DB: save evaluation, status=completed
```

The LLM grades **content only** (accuracy, completeness, structure, relevance, key-point
hits/misses, feedback, model answer). Fluency and the weighted overall score are computed
deterministically in Python; reported key-point hits are validated against the question's
actual key points.

## Decisions

| #   | Decision                                                        | Why                                                                                                    |
| --- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| 1   | **ARQ** over Celery                                             | asyncio-native like FastAPI, tiny config, built-in cron for the audio purge                            |
| 2   | **Polling** first, SSE optional                                 | works behind every proxy/PaaS; TanStack Query `refetchInterval` is trivial                             |
| 3   | Upload **through the API**, presigned **GET** for playback      | 3-min Opus ≈ 1–2 MB; server enforces size/MIME/duration (R2 has no presigned POST policies)           |
| 4   | Next.js **rewrites** `/api/*` → FastAPI                         | first-party cookies on Vercel, no CORS                                                                 |
| 5   | Native **structured output** + Pydantic, repair prompt fallback | fewer invalid responses; repair is a safety net, not the main path                                     |
| 6   | **Versioned prompts** (`grade_v1.jinja`) stored per evaluation  | eval results comparable across prompt versions                                                         |
| 7   | **faster-whisper** locally/CI, **hosted Whisper API** in prod   | free-tier CPUs are too slow/small for Whisper; one env var swaps the `STTProvider` implementation     |
| 8   | **Guest mode** + public sample report                           | recruiters can try the demo in 10 s without signing up; guest quota is lower (3/day)                   |
| 9   | Default LLM **Claude** (Haiku-class, `LLM_MODEL`), OpenAI second | low grading cost; a second implementation proves the `LLMProvider` abstraction                         |
| 10  | Backend on **Fly.io** (API + worker process groups, one image)  | two processes from one image, cheaper than two Render services                                         |
| 11  | shadcn/ui components vendored by hand in M1                     | same source as `shadcn add`; registry was unreachable from the build sandbox                           |
