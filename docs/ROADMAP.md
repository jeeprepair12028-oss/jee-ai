# Development Roadmap

The sequence below preserves the project's recorded development decisions.

## Phase 1 — Foundation audit (next task)

1. Inspect repository structure.
2. Record `git status`; preserve staged, unstaged and untracked changes.
3. Inspect frontend package/configuration/routes.
4. Inspect backend routes, schemas, services and models.
5. Inspect database and Alembic current/head revisions.
6. Run existing tests and quality checks.
7. Produce a verified audit report with completed, incomplete, broken and unknown items.

Do not reset, clean, overwrite or delete existing work during the audit.

## Phase 2 — Question Content migration

1. Create a SQLite backup using the SQLite backup API.
2. Verify backup integrity.
3. Generate the Alembic revision.
4. Review the migration diff.
5. Confirm only intended Question Options, Answer Keys and Marking Schemes tables/indexes/constraints are included.
6. Apply migration only after review.
7. Run Alembic checks, SQLite integrity check, foreign-key check and regression tests.

## Phase 3 — Deterministic Evaluator

- Mathematical expression parsing and equivalence
- Numeric/integer tolerance policy
- Unit and dimensional validation
- Marking-scheme evaluation
- Chemistry-specific deterministic checks where feasible
- Extensive edge-case and regression tests

Candidate tools recorded for evaluation: SymPy, NumPy, SciPy, Pint and mpmath. Install and licence compatibility must be checked in the actual environment.

## Phase 4 — Practice Attempt Engine

- Attempt lifecycle
- Answer submission
- Evaluation integration
- Marks calculation
- Attempt persistence
- Question/answer history
- API and service tests

## Phase 5 — Zero-cost AI verification and benchmarking

- Verify each exact model name and provider endpoint.
- Check licence, personal-use rights, free-tier terms, quotas, rate limits and privacy.
- Check hardware/runtime compatibility.
- Benchmark relevant models on the same fixed authentic JEE question set.
- Follow TRY-1 → TRY-2 → TRY-3.
- Record version, date, score, latency, memory and decision.
- Never assume that a model name in an old blueprint is real or currently available.

## Phase 6 onward

1. PYQ ingestion and provenance
2. Question search, tagging and retrieval
3. Practice/question generation
4. CBT
5. Analytics and mistake notebook
6. Study planner and revision
7. OCR and handwriting
8. Advanced intelligence systems
9. Frontend integration and polish
10. Security, regression, packaging and deployment

## Definition of done

A feature is complete only when:
- Implementation exists in the repository.
- Expected behaviour is specified.
- Relevant tests pass.
- Failure cases are handled.
- Data integrity and privacy are considered.
- UI/API integration is verified where applicable.
- Documentation reflects the actual implementation.
