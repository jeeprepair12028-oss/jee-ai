from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_db
from app.models.catalog import Topic
from app.models.question_bank import Question, QuestionSource
from app.schemas.question_bank import (
    QuestionCreate,
    QuestionRead,
    QuestionSourceCreate,
    QuestionSourceRead,
)

router = APIRouter(tags=["Question Bank"])


def is_expected_unique_violation(error: IntegrityError, columns: str) -> bool:
    original = error.orig
    return (
        getattr(original, "sqlite_errorname", None) == "SQLITE_CONSTRAINT_UNIQUE"
        and str(original) == f"UNIQUE constraint failed: {columns}"
    )


@router.post(
    "/question-sources",
    response_model=QuestionSourceRead,
    status_code=status.HTTP_201_CREATED,
)
def create_question_source(
    payload: QuestionSourceCreate,
    db: Session = Depends(get_db),
):
    source = QuestionSource(**payload.model_dump())
    db.add(source)

    try:
        db.commit()
        db.refresh(source)
    except IntegrityError as error:
        db.rollback()
        if is_expected_unique_violation(error, "question_sources.code"):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A question source with this code already exists.",
            ) from error
        raise

    return source


@router.get(
    "/question-sources",
    response_model=list[QuestionSourceRead],
)
def list_question_sources(
    db: Session = Depends(get_db),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    statement = (
        select(QuestionSource)
        .order_by(QuestionSource.id.asc())
        .limit(limit)
        .offset(offset)
    )
    return db.scalars(statement).all()


@router.post(
    "/questions",
    response_model=QuestionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_question(
    payload: QuestionCreate,
    db: Session = Depends(get_db),
):
    source = db.get(QuestionSource, payload.source_id)

    if source is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question source not found.",
        )

    topics: list[Topic] = []

    if payload.topic_ids:
        topic_statement = select(Topic).where(Topic.id.in_(payload.topic_ids))
        topics = list(db.scalars(topic_statement).all())

        found_ids = {topic.id for topic in topics}
        missing_ids = set(payload.topic_ids) - found_ids

        if missing_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or more topic IDs do not exist.",
            )

        inactive_ids = [topic.id for topic in topics if not topic.is_active]
        if inactive_ids:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Inactive topics cannot be assigned to new questions.",
            )

    question_data = payload.model_dump(exclude={"topic_ids"})
    question = Question(**question_data)
    question.topics = topics

    db.add(question)

    try:
        db.commit()
        db.refresh(question)
    except IntegrityError as error:
        db.rollback()
        if is_expected_unique_violation(
            error, "questions.source_id, questions.source_item_key"
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This question conflicts with an existing record.",
            ) from error
        raise

    return db.scalar(
        select(Question)
        .options(selectinload(Question.topics))
        .where(Question.id == question.id)
    )


@router.get(
    "/questions",
    response_model=list[QuestionRead],
)
def list_questions(
    db: Session = Depends(get_db),
    source_id: int | None = Query(default=None, gt=0),
    topic_id: int | None = Query(default=None, gt=0),
    exam_year: int | None = Query(default=None, gt=0),
    difficulty: str | None = Query(default=None, min_length=1, max_length=30),
    include_inactive: bool = Query(default=False),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    statement = select(Question).options(selectinload(Question.topics))

    if not include_inactive:
        statement = statement.where(Question.is_active.is_(True))

    if source_id is not None:
        statement = statement.where(Question.source_id == source_id)

    if topic_id is not None:
        statement = statement.where(Question.topics.any(Topic.id == topic_id))

    if exam_year is not None:
        statement = statement.where(Question.exam_year == exam_year)

    if difficulty is not None:
        statement = statement.where(Question.difficulty == difficulty.strip().lower())

    statement = statement.order_by(Question.id.desc()).limit(limit).offset(offset)

    return db.scalars(statement).all()


@router.get(
    "/questions/{question_id}",
    response_model=QuestionRead,
)
def get_question(
    question_id: int,
    db: Session = Depends(get_db),
):
    statement = (
        select(Question)
        .options(selectinload(Question.topics))
        .where(Question.id == question_id)
    )

    question = db.scalar(statement)

    if question is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found.",
        )

    return question
