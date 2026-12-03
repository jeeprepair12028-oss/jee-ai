from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.question_bank import Question


from app.db.session import Base


class QuestionOption(Base):
    __tablename__ = "question_options"
    __table_args__ = (
        UniqueConstraint(
            "question_id",
            "option_key",
            name="uq_question_option_key",
        ),
        UniqueConstraint(
            "question_id",
            "display_order",
            name="uq_question_option_order",
        ),
        CheckConstraint(
            "display_order >= 0",
            name="ck_question_option_display_order",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    option_key: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)

    question: Mapped["Question"] = relationship(
        back_populates="options",
    )


class QuestionAnswerKey(Base):
    __tablename__ = "question_answer_keys"
    __table_args__ = (
        UniqueConstraint(
            "question_id",
            "version",
            name="uq_question_answer_key_version",
        ),
        CheckConstraint("version >= 1", name="ck_answer_key_version"),
        CheckConstraint(
            "answer_format IN "
            "('single_correct', 'multiple_correct', 'numerical', "
            "'integer', 'matching', 'matrix_matching')",
            name="ck_answer_key_format",
        ),
        CheckConstraint(
            "status IN ('draft', 'published', 'retired')",
            name="ck_answer_key_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    answer_format: Mapped[str] = mapped_column(String(30), nullable=False)
    answer_data: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        default="draft",
        nullable=False,
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    provenance_note: Mapped[str | None] = mapped_column(Text)
    verification_note: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    question: Mapped["Question"] = relationship(
        back_populates="answer_keys",
    )


class QuestionMarkingScheme(Base):
    __tablename__ = "question_marking_schemes"
    __table_args__ = (
        UniqueConstraint(
            "question_id",
            "exam_code",
            "version",
            name="uq_question_marking_scheme_version",
        ),
        CheckConstraint("version >= 1", name="ck_marking_scheme_version"),
        CheckConstraint(
            "exam_code IN ('JEE_MAIN', 'JEE_ADVANCED', 'CUSTOM')",
            name="ck_marking_scheme_exam_code",
        ),
        CheckConstraint(
            "maximum_marks > 0",
            name="ck_marking_scheme_maximum_marks",
        ),
        CheckConstraint(
            "correct_marks >= 0",
            name="ck_marking_scheme_correct_marks",
        ),
        CheckConstraint(
            "correct_marks <= maximum_marks",
            name="ck_marking_scheme_correct_not_above_maximum",
        ),
        CheckConstraint(
            "incorrect_marks <= 0",
            name="ck_marking_scheme_incorrect_marks",
        ),
        CheckConstraint(
            "unattempted_marks <= 0",
            name="ck_marking_scheme_unattempted_marks",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    exam_code: Mapped[str] = mapped_column(
        String(20),
        default="CUSTOM",
        nullable=False,
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)

    maximum_marks: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        nullable=False,
    )
    correct_marks: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        nullable=False,
    )
    incorrect_marks: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        default=Decimal(0),
        nullable=False,
    )
    unattempted_marks: Mapped[Decimal] = mapped_column(
        Numeric(8, 2),
        default=Decimal(0),
        nullable=False,
    )
    allows_partial_credit: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    scoring_rules: Mapped[dict[str, Any] | None] = mapped_column(JSON)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

    question: Mapped["Question"] = relationship(
        back_populates="marking_schemes",
    )
