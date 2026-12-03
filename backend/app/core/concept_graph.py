from collections import deque
from collections.abc import Sequence
from typing import Any, cast

from sqlalchemy import delete, insert, select
from sqlalchemy.engine import CursorResult
from sqlalchemy.orm import Session

from app.models.catalog import Concept, concept_prerequisites


class ConceptGraphError(Exception):
    """Base exception for concept graph operations."""


class ConceptNotFoundError(ConceptGraphError):
    pass


class ConceptSelfDependencyError(ConceptGraphError):
    pass


class ConceptCycleError(ConceptGraphError):
    pass


def _require_concept(db: Session, concept_id: int) -> None:
    exists = db.scalar(select(Concept.id).where(Concept.id == concept_id))
    if exists is None:
        raise ConceptNotFoundError(f"Concept {concept_id} does not exist.")


def _reachable(
    db: Session,
    start_id: int,
    target_id: int,
) -> bool:
    """Follow prerequisite edges and check whether target is reachable."""
    pending = deque([start_id])
    visited = {start_id}

    while pending:
        current_id = pending.popleft()

        if current_id == target_id:
            return True

        next_ids: Sequence[int] = db.scalars(
            select(concept_prerequisites.c.prerequisite_concept_id)
            .where(concept_prerequisites.c.concept_id == current_id)
            .order_by(concept_prerequisites.c.prerequisite_concept_id)
        ).all()

        for next_id in next_ids:
            if next_id not in visited:
                visited.add(next_id)
                pending.append(next_id)

    return False


def add_prerequisite(
    db: Session,
    concept_id: int,
    prerequisite_concept_id: int,
) -> bool:
    """
    Add concept -> prerequisite edge.

    Returns True if inserted, False if it already existed.
    Does not commit; caller owns the transaction.
    """
    _require_concept(db, concept_id)
    _require_concept(db, prerequisite_concept_id)

    if concept_id == prerequisite_concept_id:
        raise ConceptSelfDependencyError("A concept cannot be its own prerequisite.")

    existing = db.execute(
        select(concept_prerequisites.c.concept_id).where(
            concept_prerequisites.c.concept_id == concept_id,
            concept_prerequisites.c.prerequisite_concept_id == prerequisite_concept_id,
        )
    ).first()

    if existing is not None:
        return False

    # If prerequisite already depends (directly or indirectly) on
    # this concept, adding this edge would create a cycle.
    if _reachable(db, prerequisite_concept_id, concept_id):
        raise ConceptCycleError(
            "Adding this prerequisite would create a dependency cycle."
        )

    db.execute(
        insert(concept_prerequisites).values(
            concept_id=concept_id,
            prerequisite_concept_id=prerequisite_concept_id,
        )
    )
    db.flush()
    return True


def remove_prerequisite(
    db: Session,
    concept_id: int,
    prerequisite_concept_id: int,
) -> bool:
    """
    Remove a direct prerequisite edge.

    Returns True if an edge was removed, False if it did not exist.
    Does not commit; caller owns the transaction.
    """
    _require_concept(db, concept_id)
    _require_concept(db, prerequisite_concept_id)

    result = cast(
        CursorResult[Any],
        db.execute(
            delete(concept_prerequisites).where(
                concept_prerequisites.c.concept_id == concept_id,
                concept_prerequisites.c.prerequisite_concept_id
                == prerequisite_concept_id,
            )
        ),
    )
    db.flush()
    return result.rowcount > 0


def get_all_prerequisite_ids(
    db: Session,
    concept_id: int,
) -> tuple[int, ...]:
    """Return all direct and transitive prerequisites without duplicates."""
    _require_concept(db, concept_id)

    pending = deque([concept_id])
    visited = {concept_id}
    result: set[int] = set()

    while pending:
        current_id = pending.popleft()

        next_ids: Sequence[int] = db.scalars(
            select(concept_prerequisites.c.prerequisite_concept_id)
            .where(concept_prerequisites.c.concept_id == current_id)
            .order_by(concept_prerequisites.c.prerequisite_concept_id)
        ).all()

        for next_id in next_ids:
            if next_id not in visited:
                visited.add(next_id)
                result.add(next_id)
                pending.append(next_id)

    return tuple(sorted(result))


def get_all_dependent_ids(
    db: Session,
    concept_id: int,
) -> tuple[int, ...]:
    """Return all direct and transitive concepts depending on this concept."""
    _require_concept(db, concept_id)

    pending = deque([concept_id])
    visited = {concept_id}
    result: set[int] = set()

    while pending:
        current_id = pending.popleft()

        next_ids: Sequence[int] = db.scalars(
            select(concept_prerequisites.c.concept_id)
            .where(concept_prerequisites.c.prerequisite_concept_id == current_id)
            .order_by(concept_prerequisites.c.concept_id)
        ).all()

        for next_id in next_ids:
            if next_id not in visited:
                visited.add(next_id)
                result.add(next_id)
                pending.append(next_id)

    return tuple(sorted(result))
