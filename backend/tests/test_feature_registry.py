import pytest

from app.core.feature_registry import (
    CATEGORY_LIMITS,
    EXPECTED_FEATURE_COUNT,
    Feature,
    FeatureCategory,
    FeatureRegistry,
    FeatureStatus,
)


def make_feature(
    feature_id="STUDY-001",
    category=FeatureCategory.STUDY_LEARNING,
    status=FeatureStatus.PLANNED,
):
    return Feature(
        feature_id=feature_id,
        name="Test feature",
        category=category,
        status=status,
    )


def test_registry_adds_and_retrieves_feature():
    registry = FeatureRegistry()
    feature = make_feature()

    registry.add(feature)

    assert registry.get("STUDY-001") == feature
    assert registry.count() == 1


def test_duplicate_feature_id_is_rejected():
    registry = FeatureRegistry()
    registry.add(make_feature())

    with pytest.raises(ValueError, match="Duplicate feature ID"):
        registry.add(make_feature())


def test_lifecycle_allows_sequential_transitions():
    registry = FeatureRegistry([make_feature()])

    assert (
        registry.transition("STUDY-001", FeatureStatus.BUILDING).status
        == FeatureStatus.BUILDING
    )

    assert (
        registry.transition("STUDY-001", FeatureStatus.IMPLEMENTED).status
        == FeatureStatus.IMPLEMENTED
    )

    assert (
        registry.transition("STUDY-001", FeatureStatus.TESTED).status
        == FeatureStatus.TESTED
    )


def test_lifecycle_rejects_skipping_stages():
    registry = FeatureRegistry([make_feature()])

    with pytest.raises(ValueError, match="Invalid transition"):
        registry.transition("STUDY-001", FeatureStatus.TESTED)


def test_tested_feature_cannot_be_demoted_or_retested():
    registry = FeatureRegistry([make_feature(status=FeatureStatus.TESTED)])

    with pytest.raises(ValueError, match="Invalid transition"):
        registry.transition("STUDY-001", FeatureStatus.BUILDING)


def test_category_capacity_is_enforced():
    registry = FeatureRegistry(
        [
            make_feature(
                feature_id=f"STUDY-{index:03}",
                category=FeatureCategory.STUDY_LEARNING,
            )
            for index in range(CATEGORY_LIMITS[FeatureCategory.STUDY_LEARNING] + 1)
        ]
    )

    with pytest.raises(ValueError, match="exceeds"):
        registry.validate_inventory()


def test_complete_inventory_rejects_missing_features():
    registry = FeatureRegistry()

    with pytest.raises(ValueError, match="Incomplete feature inventory"):
        registry.validate_inventory(require_complete=True)


def test_expected_scope_is_152():
    assert sum(CATEGORY_LIMITS.values()) == EXPECTED_FEATURE_COUNT


def test_registry_unknown_feature_raises_key_error():
    registry = FeatureRegistry()

    with pytest.raises(KeyError, match="Unknown feature ID"):
        registry.get("UNKNOWN-999")


@pytest.mark.parametrize(
    ("feature_id", "name"),
    [
        ("", "Valid name"),
        ("VALID-001", ""),
        ("   ", "Valid name"),
        ("VALID-002", "   "),
    ],
)
def test_feature_rejects_blank_identity_fields(feature_id, name):
    with pytest.raises(ValueError):
        Feature(
            feature_id=feature_id,
            name=name,
            category=FeatureCategory.STUDY_LEARNING,
        )


def test_registry_rejects_invalid_transition_from_implemented():
    registry = FeatureRegistry([make_feature(status=FeatureStatus.IMPLEMENTED)])

    with pytest.raises(ValueError, match="Invalid transition"):
        registry.transition("STUDY-001", FeatureStatus.BUILDING)


def test_registry_all_returns_immutable_tuple():
    features = [
        make_feature(feature_id="STUDY-001"),
        make_feature(feature_id="STUDY-002"),
    ]
    registry = FeatureRegistry(features)

    result = registry.all()

    assert isinstance(result, tuple)
    assert result == tuple(features)
