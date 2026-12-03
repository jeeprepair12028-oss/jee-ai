import pytest

from app.core.concept_graph import (
    ConceptCycleError,
    ConceptNotFoundError,
    ConceptSelfDependencyError,
    add_prerequisite,
    get_all_prerequisite_ids,
    remove_prerequisite,
)
from app.models.catalog import Concept


def make_concepts(db, topic_id, count=4):
    concepts = [
        Concept(
            topic_id=topic_id,
            code=f"GRAPH-{index}",
            name=f"Graph Concept {index}",
        )
        for index in range(count)
    ]
    db.add_all(concepts)
    db.flush()
    return concepts


def test_add_prerequisite_and_duplicate_is_safe(test_environment, sample_topic):
    db = test_environment["session"]()
    try:
        a, b, _, _ = make_concepts(db, sample_topic)

        assert add_prerequisite(db, a.id, b.id) is True
        assert add_prerequisite(db, a.id, b.id) is False

        db.commit()
        assert [item.id for item in a.prerequisites] == [b.id]
    finally:
        db.close()


def test_rejects_direct_self_dependency(test_environment, sample_topic):
    db = test_environment["session"]()
    try:
        a, _, _, _ = make_concepts(db, sample_topic)

        with pytest.raises(ConceptSelfDependencyError):
            add_prerequisite(db, a.id, a.id)
    finally:
        db.close()


def test_rejects_indirect_cycle(test_environment, sample_topic):
    db = test_environment["session"]()
    try:
        a, b, c, _ = make_concepts(db, sample_topic)

        add_prerequisite(db, a.id, b.id)
        add_prerequisite(db, b.id, c.id)

        with pytest.raises(ConceptCycleError):
            add_prerequisite(db, c.id, a.id)

        db.commit()
        assert get_all_prerequisite_ids(db, a.id) == tuple(sorted((b.id, c.id)))
    finally:
        db.close()


def test_allows_acyclic_branching_graph(test_environment, sample_topic):
    db = test_environment["session"]()
    try:
        a, b, c, d = make_concepts(db, sample_topic)

        add_prerequisite(db, a.id, b.id)
        add_prerequisite(db, a.id, c.id)
        add_prerequisite(db, b.id, d.id)
        add_prerequisite(db, c.id, d.id)

        db.commit()

        assert set(get_all_prerequisite_ids(db, a.id)) == {b.id, c.id, d.id}
    finally:
        db.close()


def test_remove_prerequisite(test_environment, sample_topic):
    db = test_environment["session"]()
    try:
        a, b, _, _ = make_concepts(db, sample_topic)

        add_prerequisite(db, a.id, b.id)
        assert remove_prerequisite(db, a.id, b.id) is True
        assert remove_prerequisite(db, a.id, b.id) is False

        db.commit()
        assert get_all_prerequisite_ids(db, a.id) == ()
    finally:
        db.close()


def test_missing_concept_is_rejected(test_environment, sample_topic):
    db = test_environment["session"]()
    try:
        a, _, _, _ = make_concepts(db, sample_topic)

        with pytest.raises(ConceptNotFoundError):
            add_prerequisite(db, a.id, 999999)
    finally:
        db.close()
