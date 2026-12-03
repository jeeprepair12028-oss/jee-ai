from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class QuestionSourceCreate(BaseModel):
    code: str = Field(min_length=1, max_length=60)
    name: str = Field(min_length=1, max_length=200)
    source_type: str = Field(min_length=1, max_length=30)

    publisher: str | None = Field(default=None, max_length=120)
    edition: str | None = Field(default=None, max_length=80)
    exam_name: str | None = Field(default=None, max_length=120)
    source_url: str | None = Field(default=None, max_length=500)
    notes: str | None = None

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        value = value.strip().upper()
        if not value:
            raise ValueError("Code cannot be blank")
        return value

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank")
        return value

    @field_validator("source_type")
    @classmethod
    def normalize_source_type(cls, value: str) -> str:
        value = value.strip().lower()
        if not value:
            raise ValueError("Source type cannot be blank")
        return value

    @field_validator("publisher", "edition", "exam_name", "source_url", "notes")
    @classmethod
    def strip_optional_strings(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class QuestionSourceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    source_type: str
    publisher: str | None
    edition: str | None
    exam_name: str | None
    source_url: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class TopicRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    chapter_id: int


class QuestionCreate(BaseModel):
    source_id: int = Field(gt=0)

    source_item_key: str | None = Field(default=None, max_length=100)
    question_number: str | None = Field(default=None, max_length=40)

    exam_year: int | None = Field(default=None, gt=0)
    session: str | None = Field(default=None, max_length=40)
    paper: str | None = Field(default=None, max_length=40)

    question_type: str = Field(default="unknown", min_length=1, max_length=40)
    difficulty: str = Field(default="unknown", min_length=1, max_length=30)

    statement: str | None = None
    answer_key: str | None = None
    solution_notes: str | None = None
    page_reference: str | None = Field(default=None, max_length=80)

    topic_ids: list[int] = Field(default_factory=list)

    @field_validator("topic_ids")
    @classmethod
    def validate_topic_ids(cls, values: list[int]) -> list[int]:
        if any(topic_id <= 0 for topic_id in values):
            raise ValueError("Topic IDs must be positive integers")
        if len(values) != len(set(values)):
            raise ValueError("Duplicate topic IDs are not allowed")
        return values

    @field_validator(
        "source_item_key",
        "question_number",
        "session",
        "paper",
        "statement",
        "answer_key",
        "solution_notes",
        "page_reference",
    )
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("question_type", "difficulty")
    @classmethod
    def strip_classification(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value.lower()


class QuestionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_id: int
    source_item_key: str | None
    question_number: str | None
    exam_year: int | None
    session: str | None
    paper: str | None
    question_type: str
    difficulty: str
    statement: str | None
    page_reference: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    topics: list[TopicRead]
