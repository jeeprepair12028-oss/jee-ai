from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.profile import ExamTarget, LearnerProfile
from app.schemas.profile import ExamTargetCreate, ProfileCreate, ProfileUpdate


class ProfileNotFoundError(Exception):
    pass


class ProfileAlreadyExistsError(Exception):
    pass


class ExamTargetAlreadyExistsError(Exception):
    pass


class ExamTargetNotFoundError(Exception):
    pass


def _is_unique_violation(error: IntegrityError, constraint: str) -> bool:
    original = error.orig
    return (
        getattr(original, "sqlite_errorname", None) == "SQLITE_CONSTRAINT_UNIQUE"
        and str(original) == f"UNIQUE constraint failed: {constraint}"
    )


def get_profile(db: Session) -> LearnerProfile | None:
    return db.scalar(
        select(LearnerProfile).where(LearnerProfile.singleton_key == "default")
    )


def create_profile(db: Session, payload: ProfileCreate) -> LearnerProfile:
    if get_profile(db) is not None:
        raise ProfileAlreadyExistsError

    profile = LearnerProfile(
        singleton_key="default",
        **payload.model_dump(mode="json"),
    )
    db.add(profile)

    try:
        db.commit()
        db.refresh(profile)
    except IntegrityError as error:
        db.rollback()
        if _is_unique_violation(error, "learner_profiles.singleton_key"):
            raise ProfileAlreadyExistsError from error
        raise

    return profile


def update_profile(
    db: Session,
    payload: ProfileUpdate,
) -> LearnerProfile:
    profile = get_profile(db)
    if profile is None:
        raise ProfileNotFoundError

    for field, value in payload.model_dump(
        exclude_unset=True,
        mode="json",
    ).items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)
    return profile


def create_exam_target(
    db: Session,
    profile_id: int,
    payload: ExamTargetCreate,
) -> ExamTarget:
    profile = db.get(LearnerProfile, profile_id)
    if profile is None or profile.singleton_key != "default":
        raise ProfileNotFoundError

    target_year = payload.target_year or profile.target_year
    target = ExamTarget(
        profile_id=profile_id,
        exam_code=payload.exam_code.value,
        target_year=target_year,
    )
    db.add(target)

    try:
        db.commit()
        db.refresh(target)
    except IntegrityError as error:
        db.rollback()
        if _is_unique_violation(
            error,
            "exam_targets.profile_id, exam_targets.exam_code, exam_targets.target_year",
        ):
            raise ExamTargetAlreadyExistsError from error
        raise

    return target


def list_exam_targets(
    db: Session,
    profile_id: int,
) -> list[ExamTarget]:
    profile = db.get(LearnerProfile, profile_id)
    if profile is None or profile.singleton_key != "default":
        raise ProfileNotFoundError

    statement = (
        select(ExamTarget)
        .where(ExamTarget.profile_id == profile_id)
        .order_by(ExamTarget.exam_code.asc(), ExamTarget.target_year.asc())
    )
    return list(db.scalars(statement).all())


def delete_exam_target(
    db: Session,
    profile_id: int,
    target_id: int,
) -> None:
    profile = db.get(LearnerProfile, profile_id)
    if profile is None or profile.singleton_key != "default":
        raise ProfileNotFoundError

    target = db.scalar(
        select(ExamTarget).where(
            ExamTarget.id == target_id,
            ExamTarget.profile_id == profile_id,
        )
    )
    if target is None:
        raise ExamTargetNotFoundError

    db.delete(target)
    db.commit()
