from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.question_content import (
        QuestionAnswerKey,
        QuestionMarkingScheme,
        QuestionOption,
    )


from app.db.session import Base
from app.models.catalog import Topic

question_topics = Table(
    "question_topics",
    Base.metadata,
    Column(
        "question_id",
        ForeignKey("questions.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "topic_id",
        ForeignKey("topics.id", ondelete="RESTRICT"),
        primary_key=True,
    ),
)


class QuestionSource(Base):
    __tablename__ = "question_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    source_type: Mapped[str] = mapped_column(String(30), nullable=False)

    publisher: Mapped[str | None] = mapped_column(String(120))
    edition: Mapped[str | None] = mapped_column(String(80))
    exam_name: Mapped[str | None] = mapped_column(String(120))
    source_url: Mapped[str | None] = mapped_column(String(500))
    notes: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    questions: Mapped[list["Question"]] = relationship(back_populates="source")


class Question(Base):
    __tablename__ = "questions"
    __table_args__ = (
        UniqueConstraint(
            "source_id",
            "source_item_key",
            name="uq_question_source_item",
        ),
        Index("ix_questions_source_id", "source_id"),
        Index("ix_questions_exam_year", "exam_year"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[int] = mapped_column(
        ForeignKey("question_sources.id", ondelete="RESTRICT"),
        nullable=False,
    )

    source_item_key: Mapped[str | None] = mapped_column(String(100))
    question_number: Mapped[str | None] = mapped_column(String(40))

    exam_year: Mapped[int | None] = mapped_column(Integer)
    session: Mapped[str | None] = mapped_column(String(40))
    paper: Mapped[str | None] = mapped_column(String(40))

    question_type: Mapped[str] = mapped_column(
        String(40), default="unknown", nullable=False
    )
    difficulty: Mapped[str] = mapped_column(
        String(30), default="unknown", nullable=False
    )

    statement: Mapped[str | None] = mapped_column(Text)
    answer_key: Mapped[str | None] = mapped_column(Text)
    solution_notes: Mapped[str | None] = mapped_column(Text)
    page_reference: Mapped[str | None] = mapped_column(String(80))

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now(), nullable=False
    )

    source: Mapped["QuestionSource"] = relationship(back_populates="questions")
    topics: Mapped[list["Topic"]] = relationship(
        secondary=question_topics,
    )
    options: Mapped[list["QuestionOption"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="QuestionOption.display_order",
    )
    answer_keys: Mapped[list["QuestionAnswerKey"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="QuestionAnswerKey.version",
    )
    marking_schemes: Mapped[list["QuestionMarkingScheme"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="QuestionMarkingScheme.version",
    )
