import pytest

from app.models.catalog import Chapter, Concept, Subject, Topic


@pytest.fixture
def catalog_data(test_environment):
    db = test_environment["session"]()

    try:
        physics = Subject(
            code="PHY",
            name="Physics",
            sort_order=2,
        )
        chemistry = Subject(
            code="CHEM",
            name="Chemistry",
            sort_order=1,
        )
        inactive_subject = Subject(
            code="MATH",
            name="Mathematics",
            is_active=False,
        )
        db.add_all([physics, chemistry, inactive_subject])
        db.flush()

        wpe = Chapter(
            subject_id=physics.id,
            code="WPE",
            name="Work Power Energy",
            sort_order=2,
        )
        mechanics = Chapter(
            subject_id=physics.id,
            code="MECH",
            name="Mechanics",
            sort_order=1,
        )
        inactive_chapter = Chapter(
            subject_id=physics.id,
            code="OLD",
            name="Inactive Chapter",
            is_active=False,
        )
        db.add_all([wpe, mechanics, inactive_chapter])
        db.flush()

        wet = Topic(
            chapter_id=wpe.id,
            code="WET",
            name="Work Energy Theorem",
            sort_order=2,
        )
        work = Topic(
            chapter_id=wpe.id,
            code="WORK",
            name="Work",
            sort_order=1,
        )
        inactive_topic = Topic(
            chapter_id=wpe.id,
            code="OLD-TOPIC",
            name="Inactive Topic",
            is_active=False,
        )
        db.add_all([wet, work, inactive_topic])
        db.flush()

        concept_b = Concept(
            topic_id=wet.id,
            code="C-B",
            name="Concept B",
            sort_order=2,
            learning_outcome="Outcome B",
        )
        concept_a = Concept(
            topic_id=wet.id,
            code="C-A",
            name="Concept A",
            sort_order=1,
        )
        inactive_concept = Concept(
            topic_id=wet.id,
            code="C-OLD",
            name="Inactive Concept",
            is_active=False,
        )
        db.add_all([concept_b, concept_a, inactive_concept])
        db.commit()

        return {
            "physics": physics.id,
            "chemistry": chemistry.id,
            "inactive_subject": inactive_subject.id,
            "wpe": wpe.id,
            "mechanics": mechanics.id,
            "inactive_chapter": inactive_chapter.id,
            "wet": wet.id,
            "work": work.id,
            "inactive_topic": inactive_topic.id,
            "concept_a": concept_a.id,
            "concept_b": concept_b.id,
            "inactive_concept": inactive_concept.id,
        }
    finally:
        db.close()


def test_list_subjects_filters_and_sorts(test_environment, catalog_data):
    response = test_environment["request"]("GET", "/api/v1/catalog/subjects")

    assert response.status_code == 200
    data = response.json()
    assert [item["code"] for item in data] == ["CHEM", "PHY"]
    assert all(item["is_active"] for item in data)


def test_list_subjects_can_include_inactive(test_environment, catalog_data):
    response = test_environment["request"](
        "GET",
        "/api/v1/catalog/subjects",
        params={"include_inactive": "true"},
    )

    assert response.status_code == 200
    assert {item["code"] for item in response.json()} == {"PHY", "CHEM", "MATH"}


def test_subject_pagination(test_environment, catalog_data):
    response = test_environment["request"](
        "GET",
        "/api/v1/catalog/subjects",
        params={"limit": 1, "offset": 1},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["code"] == "PHY"


def test_subject_chapters_filter_and_sort(test_environment, catalog_data):
    response = test_environment["request"](
        "GET",
        f"/api/v1/catalog/subjects/{catalog_data['physics']}/chapters",
    )

    assert response.status_code == 200
    assert [item["code"] for item in response.json()] == ["MECH", "WPE"]


def test_subject_chapters_include_inactive(test_environment, catalog_data):
    response = test_environment["request"](
        "GET",
        f"/api/v1/catalog/subjects/{catalog_data['physics']}/chapters",
        params={"include_inactive": "true"},
    )

    assert response.status_code == 200
    assert "OLD" in [item["code"] for item in response.json()]


def test_chapter_topics_filter_and_sort(test_environment, catalog_data):
    response = test_environment["request"](
        "GET",
        f"/api/v1/catalog/chapters/{catalog_data['wpe']}/topics",
    )

    assert response.status_code == 200
    assert [item["code"] for item in response.json()] == ["WORK", "WET"]


def test_topic_concepts_filter_and_sort(test_environment, catalog_data):
    response = test_environment["request"](
        "GET",
        f"/api/v1/catalog/topics/{catalog_data['wet']}/concepts",
    )

    assert response.status_code == 200
    data = response.json()
    assert [item["code"] for item in data] == ["C-A", "C-B"]
    assert data[1]["learning_outcome"] == "Outcome B"


def test_topic_concepts_include_inactive(test_environment, catalog_data):
    response = test_environment["request"](
        "GET",
        f"/api/v1/catalog/topics/{catalog_data['wet']}/concepts",
        params={"include_inactive": "true"},
    )

    assert response.status_code == 200
    assert "C-OLD" in [item["code"] for item in response.json()]


@pytest.mark.parametrize(
    ("path", "params"),
    [
        ("/api/v1/catalog/subjects", {"limit": 0}),
        ("/api/v1/catalog/subjects", {"limit": 201}),
        ("/api/v1/catalog/subjects", {"offset": -1}),
    ],
)
def test_invalid_pagination_returns_422(test_environment, path, params):
    response = test_environment["request"]("GET", path, params=params)
    assert response.status_code == 422


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/catalog/subjects/999999/chapters",
        "/api/v1/catalog/chapters/999999/topics",
        "/api/v1/catalog/topics/999999/concepts",
    ],
)
def test_missing_parent_returns_404(test_environment, path):
    response = test_environment["request"]("GET", path)
    assert response.status_code == 404


def test_inactive_subject_hides_chapters_by_default(
    test_environment,
    catalog_data,
):
    response = test_environment["request"](
        "GET",
        f"/api/v1/catalog/subjects/{catalog_data['inactive_subject']}/chapters",
    )
    assert response.status_code == 404


def test_inactive_subject_can_be_requested_explicitly(
    test_environment,
    catalog_data,
):
    response = test_environment["request"](
        "GET",
        f"/api/v1/catalog/subjects/{catalog_data['inactive_subject']}/chapters",
        params={"include_inactive": "true"},
    )
    assert response.status_code == 200
    assert response.json() == []


def test_inactive_chapter_hides_topics_by_default(
    test_environment,
    catalog_data,
):
    response = test_environment["request"](
        "GET",
        f"/api/v1/catalog/chapters/{catalog_data['inactive_chapter']}/topics",
    )
    assert response.status_code == 404


def test_inactive_topic_hides_concepts_by_default(
    test_environment,
    catalog_data,
):
    response = test_environment["request"](
        "GET",
        f"/api/v1/catalog/topics/{catalog_data['inactive_topic']}/concepts",
    )
    assert response.status_code == 404
