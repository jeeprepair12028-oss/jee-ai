from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class LearnerProfile(Base):
    __tablename__ = "learner_profiles"
    __table_args__ = (
        UniqueConstraint("singleton_key", name="uq_learner_profile_singleton"),
        CheckConstraint(
            "academic_stage IN "
            "('class_9', 'class_10', 'class_11', 'class_12', 'dropper', 'other')",
            name="ck_learner_profile_academic_stage",
        ),
        CheckConstraint(
            "target_year >= 2026 AND target_year <= 2100",
            name="ck_learner_profile_target_year",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    singleton_key: Mapped[str] = mapped_column(
        String(20), default="default", nullable=False
    )
    display_name: Mapped[str | None] = mapped_column(String(80))
    academic_stage: Mapped[str] = mapped_column(String(20), nullable=False)
    target_year: Mapped[int] = mapped_column(Integer, nullable=False)
    timezone: Mapped[str] = mapped_column(
        String(64), default="Asia/Kolkata", nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    exam_targets: Mapped[list["ExamTarget"]] = relationship(
        back_populates="profile",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class ExamTarget(Base):
    __tablename__ = "exam_targets"
    __table_args__ = (
        UniqueConstraint(
            "profile_id",
            "exam_code",
            "target_year",
            name="uq_exam_target_profile_exam_year",
        ),
        CheckConstraint(
            "exam_code IN ('JEE_MAIN', 'JEE_ADVANCED')",
            name="ck_exam_target_exam_code",
        ),
        CheckConstraint(
            "target_year >= 2026 AND target_year <= 2100",
            name="ck_exam_target_year",
        ),
        Index("ix_exam_targets_profile_id", "profile_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    profile_id: Mapped[int] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
    )
    exam_code: Mapped[str] = mapped_column(String(30), nullable=False)
    target_year: Mapped[int] = mapped_column(Integer, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    profile: Mapped["LearnerProfile"] = relationship(back_populates="exam_targets")
