from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.concept_graph import (
    ConceptCycleError,
    ConceptNotFoundError,
    ConceptSelfDependencyError,
    add_prerequisite,
    get_all_dependent_ids,
    get_all_prerequisite_ids,
    remove_prerequisite,
)
from app.models.catalog import Concept
from app.schemas.concept_graph import (
    ConceptGraphRead,
    PrerequisiteCreate,
    PrerequisiteMutationRead,
    PrerequisiteRemovalRead,
)

router = APIRouter(prefix="/concepts", tags=["Concept Graph"])


def _map_graph_error(error: Exception) -> HTTPException:
    if isinstance(error, ConceptNotFoundError):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )

    if isinstance(error, (ConceptCycleError, ConceptSelfDependencyError)):
        return HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )

    raise error


def _load_concepts(db: Session, concept_ids: tuple[int, ...]):
    if not concept_ids:
        return []

    statement = (
        select(Concept).where(Concept.id.in_(concept_ids)).order_by(Concept.id.asc())
    )
    return db.scalars(statement).all()


@router.post(
    "/{concept_id}/prerequisites",
    response_model=PrerequisiteMutationRead,
)
def create_prerequisite(
    concept_id: int,
    payload: PrerequisiteCreate,
    db: Session = Depends(get_db),
):
    try:
        created = add_prerequisite(
            db,
            concept_id,
            payload.prerequisite_concept_id,
        )
        db.commit()
    except (
        ConceptNotFoundError,
        ConceptCycleError,
        ConceptSelfDependencyError,
    ) as error:
        db.rollback()
        raise _map_graph_error(error) from error
    except Exception:
        db.rollback()
        raise

    return PrerequisiteMutationRead(
        concept_id=concept_id,
        prerequisite_concept_id=payload.prerequisite_concept_id,
        created=created,
        message="Prerequisite created." if created else "Prerequisite already exists.",
    )


@router.delete(
    "/{concept_id}/prerequisites/{prerequisite_id}",
    response_model=PrerequisiteRemovalRead,
)
def delete_prerequisite(
    concept_id: int,
    prerequisite_id: int,
    db: Session = Depends(get_db),
):
    try:
        removed = remove_prerequisite(db, concept_id, prerequisite_id)
        db.commit()
    except ConceptNotFoundError as error:
        db.rollback()
        raise _map_graph_error(error) from error
    except Exception:
        db.rollback()
        raise

    return PrerequisiteRemovalRead(
        concept_id=concept_id,
        prerequisite_concept_id=prerequisite_id,
        removed=removed,
    )


@router.get(
    "/{concept_id}/prerequisites",
    response_model=ConceptGraphRead,
)
def list_prerequisites(
    concept_id: int,
    db: Session = Depends(get_db),
):
    try:
        ids = get_all_prerequisite_ids(db, concept_id)
    except ConceptNotFoundError as error:
        raise _map_graph_error(error) from error

    return ConceptGraphRead(
        concept_id=concept_id,
        related_concepts=_load_concepts(db, ids),
    )


@router.get(
    "/{concept_id}/dependents",
    response_model=ConceptGraphRead,
)
def list_dependents(
    concept_id: int,
    db: Session = Depends(get_db),
):
    try:
        ids = get_all_dependent_ids(db, concept_id)
    except ConceptNotFoundError as error:
        raise _map_graph_error(error) from error

    return ConceptGraphRead(
        concept_id=concept_id,
        related_concepts=_load_concepts(db, ids),
    )
