# JEE OS 2028

**A local-first, free-first personal preparation operating system for JEE Main and JEE Advanced.**

> Project status: **In development — foundation/backend stage**
> This repository describes the intended product and the last recorded implementation state. Features are not considered complete until verified in the live codebase and tested.

## Vision

JEE OS 2028 aims to bring the major parts of a JEE aspirant's preparation workflow into one application:

- Doubt solving for Physics, Chemistry and Mathematics
- Authentic PYQ organisation, search and analysis
- Adaptive practice and AI-assisted question generation
- Deterministic answer evaluation and CBT mock tests
- Mistake tracking, performance analytics and revision
- Study planning and preparation-readiness analysis
- Image/OCR and handwritten-solution assistance
- Independent verification of AI-generated solutions

The system is intended for personal learning use. It is not an official JEE product and is not affiliated with NTA, IITs or any coaching provider.

## Core engineering principles

1. **Deterministic correctness:** use deterministic code for scoring, marking schemes, numeric checks and mathematical validation wherever possible. An LLM must not be the sole authority for final marks.
2. **Evidence-based model selection:** verify model existence, exact version, licence, availability, free-tier terms, rate limits, privacy and hardware fit before adoption.
3. **Fallback order:** each model role follows the project's TRY-1 → TRY-2 → TRY-3 order. A fallback is used only when the higher-priority option fails defined checks.
4. **PYQ provenance:** record source, year, paper/session, question number and verification status. Never label AI-generated questions as authentic PYQs.
5. **Local-first and ₹0 target:** prefer local/open tooling and genuinely free access. Do not introduce paid services, subscriptions or trials without explicit approval.
6. **No unverified completion claims:** a feature is complete only after implementation and relevant tests have been checked.
7. **Copyright compliance:** store or process only material the user is entitled to use. Do not redistribute copyrighted books or question collections without permission.

## Current recorded technology foundation

| Layer | Recorded choice |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Routing/state | React Router, Zustand |
| Charts/icons | Recharts, Lucide |
| Backend | FastAPI, SQLAlchemy, Pydantic |
| Database | SQLite |
| Migrations | Alembic |
| Local model runtime | Ollama |
| Recorded local model | Qwen2.5 1.5B |

Versions and installed packages must be verified against the current repository before relying on this table.

## Recorded implementation status

The last recorded project state includes:

- Frontend foundation and initial configuration
- FastAPI backend foundation
- SQLite and SQLAlchemy setup
- Alembic configuration
- Question Bank foundation
- Concept Graph foundation
- Learner Profile and Exam Target APIs
- Question Options, Answer Keys and Marking Schemes model definitions
- Ollama installed and Qwen2.5 1.5B downloaded

The Question Content migration was still pending in the last recorded state. The full UI, deterministic evaluator, practice engine, AI integrations and most product features were not yet verified as complete.

Earlier checks recorded 98 passing backend tests, Ruff checks, formatting checks and mypy checks. These are historical results, not a claim that the current working tree passes.

## Planned development sequence

1. Foundation audit of the live repository
2. Review and safely apply Question Content migration
3. Deterministic Evaluator
4. Practice Attempt Engine
5. Verify and benchmark AI providers/models under the zero-cost constraint
6. PYQ intelligence and practice/question-generation systems
7. CBT mock test engine
8. Analytics and mistake notebook
9. Study planner and revision intelligence
10. OCR, image and handwriting systems
11. Seven advanced intelligence systems
12. Complete UI integration, security, testing and packaging

See [`docs/ROADMAP.md`](docs/ROADMAP.md) for details.

## Repository structure (target)

```text
jee-os/
├── README.md
├── LICENSE                 # Add only after choosing a licence
├── .gitignore
├── frontend/
├── backend/
└── docs/
    ├── ARCHITECTURE.md
    ├── FEATURES.md
    ├── ROADMAP.md
    ├── AI_MODELS.md
    ├── DATA_AND_COPYRIGHT.md
    └── PROJECT_STATUS.md
```

This is a target/documentation structure, not a verified listing of the current local repository.

## Getting involved

The project is currently being developed for personal use. Before contributing or publishing code/data, review the licence, dependency licences, data provenance and security implications.

## Disclaimer

JEE OS is an independent educational software project. Exam formats, marking schemes, official papers and model-provider terms can change. Verify current official sources before relying on them.
