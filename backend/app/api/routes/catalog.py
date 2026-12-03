from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.catalog import Chapter, Concept, Subject, Topic
from app.schemas.catalog import (
    CatalogChapterRead,
    CatalogConceptRead,
    CatalogSubjectRead,
    CatalogTopicRead,
)

router = APIRouter(prefix="/catalog", tags=["Academic Catalog"])


def _require_active_or_included(
    db: Session,
    model: type,
    record_id: int,
    include_inactive: bool,
    label: str,
):
    record = db.get(model, record_id)

    if record is None or (not include_inactive and not record.is_active):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{label} not found.",
        )

    return record


@router.get("/subjects", response_model=list[CatalogSubjectRead])
def list_subjects(
    db: Session = Depends(get_db),
    include_inactive: bool = Query(default=False),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    statement = select(Subject)

    if not include_inactive:
        statement = statement.where(Subject.is_active.is_(True))

    statement = (
        statement.order_by(Subject.sort_order.asc(), Subject.id.asc())
        .limit(limit)
        .offset(offset)
    )

    return db.scalars(statement).all()


@router.get(
    "/subjects/{subject_id}/chapters",
    response_model=list[CatalogChapterRead],
)
def list_subject_chapters(
    subject_id: int,
    db: Session = Depends(get_db),
    include_inactive: bool = Query(default=False),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    _require_active_or_included(db, Subject, subject_id, include_inactive, "Subject")

    statement = select(Chapter).where(Chapter.subject_id == subject_id)

    if not include_inactive:
        statement = statement.where(Chapter.is_active.is_(True))

    statement = (
        statement.order_by(Chapter.sort_order.asc(), Chapter.id.asc())
        .limit(limit)
        .offset(offset)
    )

    return db.scalars(statement).all()


@router.get(
    "/chapters/{chapter_id}/topics",
    response_model=list[CatalogTopicRead],
)
def list_chapter_topics(
    chapter_id: int,
    db: Session = Depends(get_db),
    include_inactive: bool = Query(default=False),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    _require_active_or_included(db, Chapter, chapter_id, include_inactive, "Chapter")

    statement = select(Topic).where(Topic.chapter_id == chapter_id)

    if not include_inactive:
        statement = statement.where(Topic.is_active.is_(True))

    statement = (
        statement.order_by(Topic.sort_order.asc(), Topic.id.asc())
        .limit(limit)
        .offset(offset)
    )

    return db.scalars(statement).all()


@router.get(
    "/topics/{topic_id}/concepts",
    response_model=list[CatalogConceptRead],
)
def list_topic_concepts(
    topic_id: int,
    db: Session = Depends(get_db),
    include_inactive: bool = Query(default=False),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    _require_active_or_included(db, Topic, topic_id, include_inactive, "Topic")

    statement = select(Concept).where(Concept.topic_id == topic_id)

    if not include_inactive:
        statement = statement.where(Concept.is_active.is_(True))

    statement = (
        statement.order_by(Concept.sort_order.asc(), Concept.id.asc())
        .limit(limit)
        .offset(offset)
    )

    return db.scalars(statement).all()
