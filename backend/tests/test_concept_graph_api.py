def create_concepts(test_environment, topic_id, count=3):
    db = test_environment["session"]()
    try:
        from app.models.catalog import Concept

        concepts = [
            Concept(
                topic_id=topic_id,
                code=f"API-GRAPH-{i}",
                name=f"API Graph Concept {i}",
            )
            for i in range(count)
        ]
        db.add_all(concepts)
        db.commit()
        return [concept.id for concept in concepts]
    finally:
        db.close()


def test_api_add_and_list_prerequisites(test_environment, sample_topic):
    ids = create_concepts(test_environment, sample_topic)
    request = test_environment["request"]

    response = request(
        "POST",
        f"/api/v1/concepts/{ids[0]}/prerequisites",
        json={"prerequisite_concept_id": ids[1]},
    )
    assert response.status_code == 200
    assert response.json()["created"] is True

    duplicate = request(
        "POST",
        f"/api/v1/concepts/{ids[0]}/prerequisites",
        json={"prerequisite_concept_id": ids[1]},
    )
    assert duplicate.status_code == 200
    assert duplicate.json()["created"] is False

    listed = request("GET", f"/api/v1/concepts/{ids[0]}/prerequisites")
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()["related_concepts"]] == [ids[1]]


def test_api_rejects_cycle_with_conflict(test_environment, sample_topic):
    ids = create_concepts(test_environment, sample_topic)
    request = test_environment["request"]

    first = request(
        "POST",
        f"/api/v1/concepts/{ids[0]}/prerequisites",
        json={"prerequisite_concept_id": ids[1]},
    )
    assert first.status_code == 200

    second = request(
        "POST",
        f"/api/v1/concepts/{ids[1]}/prerequisites",
        json={"prerequisite_concept_id": ids[0]},
    )
    assert second.status_code == 409


def test_api_returns_dependents(test_environment, sample_topic):
    ids = create_concepts(test_environment, sample_topic)
    request = test_environment["request"]

    response = request(
        "POST",
        f"/api/v1/concepts/{ids[0]}/prerequisites",
        json={"prerequisite_concept_id": ids[1]},
    )
    assert response.status_code == 200

    dependents = request("GET", f"/api/v1/concepts/{ids[1]}/dependents")
    assert dependents.status_code == 200
    assert [item["id"] for item in dependents.json()["related_concepts"]] == [ids[0]]


def test_api_remove_prerequisite(test_environment, sample_topic):
    ids = create_concepts(test_environment, sample_topic)
    request = test_environment["request"]

    request(
        "POST",
        f"/api/v1/concepts/{ids[0]}/prerequisites",
        json={"prerequisite_concept_id": ids[1]},
    )

    removed = request(
        "DELETE",
        f"/api/v1/concepts/{ids[0]}/prerequisites/{ids[1]}",
    )
    assert removed.status_code == 200
    assert removed.json()["removed"] is True

    again = request(
        "DELETE",
        f"/api/v1/concepts/{ids[0]}/prerequisites/{ids[1]}",
    )
    assert again.status_code == 200
    assert again.json()["removed"] is False


def test_api_missing_concept_returns_404(test_environment):
    response = test_environment["request"](
        "GET", "/api/v1/concepts/999999/prerequisites"
    )
    assert response.status_code == 404


def test_api_invalid_prerequisite_payload_returns_422(test_environment, sample_topic):
    ids = create_concepts(test_environment, sample_topic)

    response = test_environment["request"](
        "POST",
        f"/api/v1/concepts/{ids[0]}/prerequisites",
        json={"prerequisite_concept_id": 0},
    )
    assert response.status_code == 422


def test_api_rejects_missing_concept_when_creating_prerequisite(
    test_environment,
    sample_topic,
):
    ids = create_concepts(test_environment, sample_topic)

    response = test_environment["request"](
        "POST",
        "/api/v1/concepts/999999/prerequisites",
        json={"prerequisite_concept_id": ids[0]},
    )

    assert response.status_code == 404


def test_api_rejects_self_dependency_with_conflict(
    test_environment,
    sample_topic,
):
    ids = create_concepts(test_environment, sample_topic)

    response = test_environment["request"](
        "POST",
        f"/api/v1/concepts/{ids[0]}/prerequisites",
        json={"prerequisite_concept_id": ids[0]},
    )

    assert response.status_code == 409


def test_api_delete_with_missing_concept_returns_404(test_environment):
    response = test_environment["request"](
        "DELETE",
        "/api/v1/concepts/999999/prerequisites/888888",
    )

    assert response.status_code == 404


def test_api_missing_concept_dependents_returns_404(test_environment):
    response = test_environment["request"](
        "GET",
        "/api/v1/concepts/999999/dependents",
    )

    assert response.status_code == 404


def test_api_empty_prerequisites_and_dependents(
    test_environment,
    sample_topic,
):
    ids = create_concepts(test_environment, sample_topic)
    request = test_environment["request"]

    prerequisites = request(
        "GET",
        f"/api/v1/concepts/{ids[0]}/prerequisites",
    )
    dependents = request(
        "GET",
        f"/api/v1/concepts/{ids[0]}/dependents",
    )

    assert prerequisites.status_code == 200
    assert prerequisites.json()["related_concepts"] == []
    assert dependents.status_code == 200
    assert dependents.json()["related_concepts"] == []


def test_graph_error_mapper_reraises_unknown_exception():
    from app.api.routes.concept_graph import _map_graph_error

    error = RuntimeError("Unexpected failure")

    try:
        _map_graph_error(error)
    except RuntimeError as raised:
        assert raised is error
    else:
        raise AssertionError("Expected the original exception to be re-raised")


def test_create_prerequisite_rolls_back_on_unexpected_error(monkeypatch):
    from unittest.mock import MagicMock

    from app.api.routes import concept_graph
    from app.schemas.concept_graph import PrerequisiteCreate

    db = MagicMock()
    error = RuntimeError("Simulated service failure")

    def fail(*args, **kwargs):
        raise error

    monkeypatch.setattr(concept_graph, "add_prerequisite", fail)

    try:
        concept_graph.create_prerequisite(
            concept_id=1,
            payload=PrerequisiteCreate(prerequisite_concept_id=2),
            db=db,
        )
    except RuntimeError as raised:
        assert raised is error
    else:
        raise AssertionError("Expected RuntimeError")

    db.rollback.assert_called_once()
    db.commit.assert_not_called()


def test_delete_prerequisite_rolls_back_on_unexpected_error(monkeypatch):
    from unittest.mock import MagicMock

    from app.api.routes import concept_graph

    db = MagicMock()
    error = RuntimeError("Simulated service failure")

    def fail(*args, **kwargs):
        raise error

    monkeypatch.setattr(concept_graph, "remove_prerequisite", fail)

    try:
        concept_graph.delete_prerequisite(
            concept_id=1,
            prerequisite_id=2,
            db=db,
        )
    except RuntimeError as raised:
        assert raised is error
    else:
        raise AssertionError("Expected RuntimeError")

    db.rollback.assert_called_once()
    db.commit.assert_not_called()
