from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.profiles import (
    ExamTargetAlreadyExistsError,
    ExamTargetNotFoundError,
    ProfileAlreadyExistsError,
    ProfileNotFoundError,
    create_exam_target,
    create_profile,
    delete_exam_target,
    get_profile,
    list_exam_targets,
    update_profile,
)
from app.schemas.profile import (
    ExamTargetCreate,
    ExamTargetRead,
    ProfileCreate,
    ProfileRead,
    ProfileUpdate,
)

router = APIRouter(tags=["Learner Profile"])


def _require_profile(profile_id: int, db: Session):
    profile = get_profile(db)
    if profile is None or profile.id != profile_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner profile not found",
        )
    return profile


@router.post(
    "/profiles",
    response_model=ProfileRead,
    status_code=status.HTTP_201_CREATED,
)
def create_profile_endpoint(
    payload: ProfileCreate,
    db: Session = Depends(get_db),
):
    try:
        return create_profile(db, payload)
    except ProfileAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A learner profile already exists",
        ) from None


@router.get("/profiles/{profile_id}", response_model=ProfileRead)
def read_profile_endpoint(
    profile_id: int,
    db: Session = Depends(get_db),
):
    return _require_profile(profile_id, db)


@router.patch("/profiles/{profile_id}", response_model=ProfileRead)
def update_profile_endpoint(
    profile_id: int,
    payload: ProfileUpdate,
    db: Session = Depends(get_db),
):
    _require_profile(profile_id, db)
    try:
        return update_profile(db, payload)
    except ProfileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner profile not found",
        ) from None


@router.post(
    "/profiles/{profile_id}/exam-targets",
    response_model=ExamTargetRead,
    status_code=status.HTTP_201_CREATED,
)
def create_exam_target_endpoint(
    profile_id: int,
    payload: ExamTargetCreate,
    db: Session = Depends(get_db),
):
    _require_profile(profile_id, db)
    try:
        return create_exam_target(db, profile_id, payload)
    except ProfileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner profile not found",
        ) from None
    except ExamTargetAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This exam target already exists",
        ) from None


@router.get(
    "/profiles/{profile_id}/exam-targets",
    response_model=list[ExamTargetRead],
)
def read_exam_targets_endpoint(
    profile_id: int,
    db: Session = Depends(get_db),
):
    try:
        return list_exam_targets(db, profile_id)
    except ProfileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner profile not found",
        ) from None


@router.delete(
    "/profiles/{profile_id}/exam-targets/{target_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_exam_target_endpoint(
    profile_id: int,
    target_id: int,
    db: Session = Depends(get_db),
):
    try:
        delete_exam_target(db, profile_id, target_id)
    except ProfileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner profile not found",
        ) from None
    except ExamTargetNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam target not found",
        ) from None

    return Response(status_code=status.HTTP_204_NO_CONTENT)
