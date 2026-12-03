# Architecture

## 1. Design goals

- Local-first operation where practical
- Replaceable AI providers behind adapters
- Deterministic evaluation separated from probabilistic language-model output
- Traceable question provenance and versioned answer keys
- Modular frontend and backend
- Testable APIs and services

## 2. Logical architecture

```text
User
 |
 v
React + TypeScript frontend
 |  screens, forms, charts, state
 v
FastAPI application
 |-- Profile / Exam Target APIs
 |-- Question Bank APIs
 |-- Concept Graph APIs
 |-- Practice / Attempt APIs (planned)
 |-- Evaluation APIs (planned)
 |
 +--> Application services
 |      |-- Deterministic evaluator (planned)
 |      |-- Practice attempt engine (planned)
 |      |-- Analytics and planning (planned)
 |      |-- AI orchestration/adapters (planned)
 |
 +--> SQLite database
 |
 +--> Optional local/cloud AI providers (not yet verified)
```

## 3. Deterministic and AI responsibilities

**Deterministic components should own:**
- Marking and negative-marking calculations
- Attempt state transitions
- Numeric and integer answer checks
- Unit/dimensional checks where supported
- Symbolic equivalence checks where supported
- Persistence and audit history

**AI components may assist with:**
- Explanation and tutoring
- Image/question interpretation
- Concept and topic suggestions
- Draft question and solution generation
- Mistake categorisation
- Search-query understanding

AI-generated answers should be independently checked when correctness matters.

## 4. Backend layers

Recommended separation:

- `api/`: HTTP routers and request/response schemas
- `models/`: SQLAlchemy database models
- `schemas/`: Pydantic schemas
- `services/`: business logic
- `db/`: session and database configuration
- `migrations/`: Alembic revisions
- `tests/`: API, service and integration tests

Confirm the actual repository layout before moving or renaming files.

## 5. Data integrity

- Use foreign keys and database constraints.
- Keep answer keys versioned.
- Keep marking schemes versioned by exam and version.
- Store provenance and verification metadata.
- Do not expose private answer-key fields through public question-read APIs.
- Back up the SQLite database before migrations.
- Verify migrations with integrity and foreign-key checks.

## 6. Security

- Do not commit API keys, tokens, passwords, private student data or database files containing personal information.
- Treat uploaded files and model outputs as untrusted input.
- Do not execute arbitrary model-generated code on the host.
- Use a restricted evaluator/sandbox design if code execution becomes necessary.
- Apply request-size limits, timeouts and validation.
