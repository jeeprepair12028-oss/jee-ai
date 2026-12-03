from sqlalchemy.exc import IntegrityError

from app.api.routes.question_bank import is_expected_unique_violation
from app.models.catalog import Topic
from app.models.question_bank import Question


def create_source(request):
    return request(
        "POST",
        "/api/v1/question-sources",
        json={
            "code": "JEE_ADV",
            "name": "JEE Advanced",
            "source_type": "exam",
            "exam_name": "JEE Advanced",
        },
    )


def test_create_and_list_source(test_environment):
    request = test_environment["request"]

    response = create_source(request)

    assert response.status_code == 201
    assert response.json()["code"] == "JEE_ADV"

    listing = request("GET", "/api/v1/question-sources")

    assert listing.status_code == 200
    assert len(listing.json()) == 1


def test_duplicate_source_returns_conflict(test_environment):
    request = test_environment["request"]

    first = create_source(request)
    second = create_source(request)

    assert first.status_code == 201
    assert second.status_code == 409


def test_create_question(test_environment, sample_topic):
    request = test_environment["request"]
    source = create_source(request)

    response = request(
        "POST",
        "/api/v1/questions",
        json={
            "source_id": source.json()["id"],
            "source_item_key": "ADV-2025-PHY-001",
            "question_number": "1",
            "exam_year": 2025,
            "question_type": "single_correct",
            "difficulty": "hard",
            "statement": "Test question statement",
            "topic_ids": [sample_topic],
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["exam_year"] == 2025
    assert len(data["topics"]) == 1
    assert data["topics"][0]["id"] == sample_topic


def test_invalid_source_returns_404(test_environment):
    response = test_environment["request"](
        "POST",
        "/api/v1/questions",
        json={"source_id": 9999},
    )

    assert response.status_code == 404


def create_question_record(
    request,
    source_id,
    source_item_key,
    exam_year=2025,
    difficulty="hard",
    topic_ids=None,
):
    return request(
        "POST",
        "/api/v1/questions",
        json={
            "source_id": source_id,
            "source_item_key": source_item_key,
            "question_number": source_item_key,
            "exam_year": exam_year,
            "question_type": "single_correct",
            "difficulty": difficulty,
            "statement": f"Test question {source_item_key}",
            "topic_ids": topic_ids or [],
        },
    )


def test_invalid_topic_returns_404(test_environment):
    request = test_environment["request"]
    source = create_source(request)

    response = create_question_record(
        request,
        source.json()["id"],
        "INVALID-TOPIC-001",
        topic_ids=[9999],
    )

    assert response.status_code == 404


def test_duplicate_question_key_returns_conflict(test_environment):
    request = test_environment["request"]
    source = create_source(request)
    source_id = source.json()["id"]

    first = create_question_record(request, source_id, "DUPLICATE-001")
    second = create_question_record(request, source_id, "DUPLICATE-001")

    assert first.status_code == 201
    assert second.status_code == 409


def test_question_filters_and_pagination(test_environment, sample_topic):
    request = test_environment["request"]
    source = create_source(request)
    source_id = source.json()["id"]

    first = create_question_record(
        request,
        source_id,
        "FILTER-001",
        exam_year=2025,
        difficulty="hard",
        topic_ids=[sample_topic],
    )
    second = create_question_record(
        request,
        source_id,
        "FILTER-002",
        exam_year=2024,
        difficulty="medium",
    )

    assert first.status_code == 201
    assert second.status_code == 201

    filtered = request(
        "GET",
        "/api/v1/questions",
        params={
            "source_id": source_id,
            "exam_year": 2025,
            "difficulty": "hard",
            "topic_id": sample_topic,
        },
    )

    assert filtered.status_code == 200
    assert len(filtered.json()) == 1
    assert filtered.json()[0]["source_item_key"] == "FILTER-001"

    paginated = request(
        "GET",
        "/api/v1/questions",
        params={"limit": 1, "offset": 0},
    )

    assert paginated.status_code == 200
    assert len(paginated.json()) == 1


def test_get_question_and_missing_question(test_environment):
    request = test_environment["request"]
    source = create_source(request)

    created = create_question_record(
        request,
        source.json()["id"],
        "DETAIL-001",
    )

    assert created.status_code == 201

    question_id = created.json()["id"]

    detail = request("GET", f"/api/v1/questions/{question_id}")
    missing = request("GET", "/api/v1/questions/9999")

    assert detail.status_code == 200
    assert detail.json()["id"] == question_id
    assert missing.status_code == 404


def test_question_source_rejects_blank_required_fields(test_environment):
    request = test_environment["request"]

    response = request(
        "POST",
        "/api/v1/question-sources",
        json={
            "code": "   ",
            "name": "JEE Advanced",
            "source_type": "exam",
        },
    )

    assert response.status_code == 422


def test_question_rejects_invalid_source_id(test_environment):
    response = test_environment["request"](
        "POST",
        "/api/v1/questions",
        json={"source_id": 0},
    )

    assert response.status_code == 422


def test_question_rejects_duplicate_topic_ids(test_environment, sample_topic):
    request = test_environment["request"]
    source = create_source(request)

    response = create_question_record(
        request,
        source.json()["id"],
        "DUPLICATE-TOPIC-001",
        topic_ids=[sample_topic, sample_topic],
    )

    assert response.status_code == 422


def test_question_list_rejects_invalid_pagination(test_environment):
    response = test_environment["request"](
        "GET",
        "/api/v1/questions",
        params={"limit": 101},
    )

    assert response.status_code == 422


def test_question_optional_text_is_normalized(test_environment):
    request = test_environment["request"]
    source = create_source(request)

    response = request(
        "POST",
        "/api/v1/questions",
        json={
            "source_id": source.json()["id"],
            "source_item_key": "  NORMALIZE-001  ",
            "question_number": "  12  ",
            "question_type": "single_correct",
            "difficulty": "hard",
            "statement": "  Question statement  ",
            "session": "   ",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["source_item_key"] == "NORMALIZE-001"
    assert data["question_number"] == "12"
    assert data["statement"] == "Question statement"
    assert data["session"] is None


class FakeSQLiteError(Exception):
    def __init__(self, message, error_name):
        super().__init__(message)
        self.sqlite_errorname = error_name


def test_unique_violation_classifier_accepts_exact_constraint():
    original = FakeSQLiteError(
        "UNIQUE constraint failed: questions.source_id, questions.source_item_key",
        "SQLITE_CONSTRAINT_UNIQUE",
    )
    error = IntegrityError("INSERT", {}, original)

    assert is_expected_unique_violation(
        error, "questions.source_id, questions.source_item_key"
    )


def test_unique_violation_classifier_rejects_not_null_constraint():
    original = FakeSQLiteError(
        "NOT NULL constraint failed: questions.statement",
        "SQLITE_CONSTRAINT_NOTNULL",
    )
    error = IntegrityError("INSERT", {}, original)

    assert not is_expected_unique_violation(
        error, "questions.source_id, questions.source_item_key"
    )


def test_source_fields_are_normalized_through_api(test_environment):
    response = test_environment["request"](
        "POST",
        "/api/v1/question-sources",
        json={
            "code": "  jee_adv_normalized ",
            "name": "  JEE Advanced  ",
            "source_type": "  EXAM  ",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["code"] == "JEE_ADV_NORMALIZED"
    assert data["name"] == "JEE Advanced"
    assert data["source_type"] == "exam"


def test_normalized_duplicate_source_code_returns_conflict(
    test_environment,
):
    request = test_environment["request"]

    first = request(
        "POST",
        "/api/v1/question-sources",
        json={
            "code": "jee_adv_case",
            "name": "JEE Advanced",
            "source_type": "exam",
        },
    )
    second = request(
        "POST",
        "/api/v1/question-sources",
        json={
            "code": " JEE_ADV_CASE ",
            "name": "Another Source",
            "source_type": "exam",
        },
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_inactive_topic_cannot_be_assigned(
    test_environment,
    sample_topic,
):
    db = test_environment["session"]()
    try:
        topic = db.get(Topic, sample_topic)
        assert topic is not None
        topic.is_active = False
        db.commit()
    finally:
        db.close()

    source = create_source(test_environment["request"])
    response = create_question_record(
        test_environment["request"],
        source.json()["id"],
        "INACTIVE-TOPIC-001",
        topic_ids=[sample_topic],
    )

    assert response.status_code == 409


def test_inactive_questions_are_hidden_unless_requested(
    test_environment,
):
    request = test_environment["request"]
    source = create_source(request)

    created = create_question_record(
        request,
        source.json()["id"],
        "INACTIVE-QUESTION-001",
    )
    assert created.status_code == 201

    db = test_environment["session"]()
    try:
        question = db.get(Question, created.json()["id"])
        assert question is not None
        question.is_active = False
        db.commit()
    finally:
        db.close()

    default_listing = request("GET", "/api/v1/questions")
    all_listing = request(
        "GET",
        "/api/v1/questions",
        params={"include_inactive": "true"},
    )

    assert default_listing.status_code == 200
    assert all_listing.status_code == 200
    assert all(item["is_active"] for item in default_listing.json())
    assert any(
        item["id"] == created.json()["id"] and not item["is_active"]
        for item in all_listing.json()
    )


class FakeSQLiteNotNullError(Exception):
    sqlite_errorname = "SQLITE_CONSTRAINT_NOTNULL"


def make_unexpected_integrity_error():
    return IntegrityError(
        "INSERT",
        {},
        FakeSQLiteNotNullError("NOT NULL constraint failed"),
    )


def test_unexpected_source_integrity_error_is_reraised_after_rollback(
    test_environment,
    monkeypatch,
):
    from sqlalchemy.orm import Session

    original_rollback = Session.rollback
    rollback_called = False

    def fail_commit(self):
        raise make_unexpected_integrity_error()

    def tracked_rollback(self):
        nonlocal rollback_called
        rollback_called = True
        return original_rollback(self)

    monkeypatch.setattr(Session, "commit", fail_commit)
    monkeypatch.setattr(Session, "rollback", tracked_rollback)

    import pytest

    with pytest.raises(IntegrityError):
        create_source(test_environment["request"])

    assert rollback_called


def test_unexpected_question_integrity_error_is_reraised_after_rollback(
    test_environment,
    monkeypatch,
):
    import pytest
    from sqlalchemy.orm import Session

    request = test_environment["request"]
    source = create_source(request)
    assert source.status_code == 201

    original_rollback = Session.rollback
    rollback_called = False

    def fail_commit(self):
        raise make_unexpected_integrity_error()

    def tracked_rollback(self):
        nonlocal rollback_called
        rollback_called = True
        return original_rollback(self)

    monkeypatch.setattr(Session, "commit", fail_commit)
    monkeypatch.setattr(Session, "rollback", tracked_rollback)

    with pytest.raises(IntegrityError):
        create_question_record(
            request,
            source.json()["id"],
            "UNEXPECTED-INTEGRITY-001",
        )

    assert rollback_called


def test_question_api_never_exposes_legacy_answer_fields(test_environment):
    request = test_environment["request"]
    source = create_source(request)

    created = request(
        "POST",
        "/api/v1/questions",
        json={
            "source_id": source.json()["id"],
            "source_item_key": "ANSWER-PRIVACY-001",
            "question_type": "single_correct",
            "difficulty": "medium",
            "statement": "A sample question",
            "answer_key": "B",
            "solution_notes": "Protected explanation",
        },
    )

    assert created.status_code == 201
    assert "answer_key" not in created.json()
    assert "solution_notes" not in created.json()

    question_id = created.json()["id"]

    detail = request("GET", f"/api/v1/questions/{question_id}")
    listing = request("GET", "/api/v1/questions")

    assert detail.status_code == 200
    assert "answer_key" not in detail.json()
    assert "solution_notes" not in detail.json()

    assert listing.status_code == 200
    matching = next(item for item in listing.json() if item["id"] == question_id)
    assert "answer_key" not in matching
    assert "solution_notes" not in matching
