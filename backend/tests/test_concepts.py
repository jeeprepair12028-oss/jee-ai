import pytest
from sqlalchemy import insert
from sqlalchemy.exc import IntegrityError

from app.models.catalog import Concept, concept_prerequisites


def test_concept_belongs_to_topic(test_environment, sample_topic):
    db = test_environment["session"]()

    try:
        concept = Concept(
            topic_id=sample_topic,
            code="WET-BASIC",
            name="Work-Energy Theorem",
            description="Relationship between net work and kinetic energy change.",
        )
        db.add(concept)
        db.commit()
        db.refresh(concept)

        assert concept.id is not None
        assert concept.topic_id == sample_topic
        assert concept.topic.name == "Work Energy Theorem"
    finally:
        db.close()


def test_concept_prerequisite_relationships(test_environment, sample_topic):
    db = test_environment["session"]()

    try:
        foundation = Concept(
            topic_id=sample_topic,
            code="WET-FOUNDATION",
            name="Work and Kinetic Energy",
        )
        advanced = Concept(
            topic_id=sample_topic,
            code="WET-ADVANCED",
            name="Work-Energy Theorem Applications",
        )

        db.add_all([foundation, advanced])
        db.flush()

        advanced.prerequisites.append(foundation)
        db.commit()

        db.refresh(advanced)
        db.refresh(foundation)

        assert foundation in advanced.prerequisites
        assert advanced in foundation.required_by
    finally:
        db.close()


def test_database_rejects_self_prerequisite(test_environment, sample_topic):
    db = test_environment["session"]()

    try:
        concept = Concept(
            topic_id=sample_topic,
            code="WET-SELF",
            name="Self prerequisite test",
        )
        db.add(concept)
        db.commit()
        db.refresh(concept)

        with pytest.raises(IntegrityError):
            db.execute(
                insert(concept_prerequisites).values(
                    concept_id=concept.id,
                    prerequisite_concept_id=concept.id,
                )
            )
            db.commit()

        db.rollback()
    finally:
        db.close()


def test_duplicate_concept_code_in_same_topic_is_rejected(
    test_environment, sample_topic
):
    db = test_environment["session"]()

    try:
        db.add_all(
            [
                Concept(
                    topic_id=sample_topic,
                    code="WET-DUPLICATE",
                    name="First concept",
                ),
                Concept(
                    topic_id=sample_topic,
                    code="WET-DUPLICATE",
                    name="Second concept",
                ),
            ]
        )

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()
    finally:
        db.close()
