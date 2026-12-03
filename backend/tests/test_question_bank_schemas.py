import pytest
from pydantic import ValidationError

from app.schemas.question_bank import QuestionCreate, QuestionSourceCreate


def test_source_name_rejects_whitespace_only():
    with pytest.raises(ValidationError, match="Name cannot be blank"):
        QuestionSourceCreate(
            code="JEE",
            name="   ",
            source_type="exam",
        )


def test_source_type_rejects_whitespace_only():
    with pytest.raises(ValidationError, match="Source type cannot be blank"):
        QuestionSourceCreate(
            code="JEE",
            name="JEE Advanced",
            source_type="   ",
        )


def test_optional_source_field_accepts_explicit_none():
    source = QuestionSourceCreate(
        code="JEE",
        name="JEE Advanced",
        source_type="exam",
        publisher=None,
    )

    assert source.publisher is None


def test_question_rejects_non_positive_topic_id():
    with pytest.raises(ValidationError, match="Topic IDs must be positive"):
        QuestionCreate(
            source_id=1,
            topic_ids=[0],
        )


def test_optional_question_text_accepts_explicit_none():
    question = QuestionCreate(
        source_id=1,
        statement=None,
    )

    assert question.statement is None


def test_question_rejects_blank_classification():
    with pytest.raises(ValidationError, match="This field cannot be blank"):
        QuestionCreate(
            source_id=1,
            question_type="   ",
        )
