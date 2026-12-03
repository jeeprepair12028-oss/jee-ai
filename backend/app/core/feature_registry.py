from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum
from typing import ClassVar


class FeatureStatus(StrEnum):
    PLANNED = "planned"
    BUILDING = "building"
    IMPLEMENTED = "implemented"
    TESTED = "tested"


class FeatureCategory(StrEnum):
    STUDY_LEARNING = "study_learning"
    QUESTION_PRACTICE = "question_practice"
    TESTS_EXAMINATION = "tests_examination"
    ANALYSIS_STRATEGY = "analysis_strategy"
    REVISION = "revision"
    PLANNING_SCHEDULING = "planning_scheduling"
    HABITS_PRODUCTIVITY = "habits_productivity"
    SMART_AI_TECHNOLOGY = "smart_ai_technology"
    ADVANCED_INTELLIGENCE = "advanced_intelligence"


CATEGORY_LIMITS = {
    FeatureCategory.STUDY_LEARNING: 21,
    FeatureCategory.QUESTION_PRACTICE: 21,
    FeatureCategory.TESTS_EXAMINATION: 15,
    FeatureCategory.ANALYSIS_STRATEGY: 23,
    FeatureCategory.REVISION: 11,
    FeatureCategory.PLANNING_SCHEDULING: 20,
    FeatureCategory.HABITS_PRODUCTIVITY: 10,
    FeatureCategory.SMART_AI_TECHNOLOGY: 24,
    FeatureCategory.ADVANCED_INTELLIGENCE: 7,
}

ADVANCED_SYSTEMS = (
    "Solution Red-Team",
    "Concept Graph Intelligence",
    "Unseen Problem Mastery Test",
    "Solver Comparison",
    "Academic Timeline Replay",
    "Opportunity Cost Tracker",
    "Exam Readiness Gate",
)

EXPECTED_FEATURE_COUNT = 152


@dataclass(frozen=True, slots=True)
class Feature:
    feature_id: str
    name: str
    category: FeatureCategory
    status: FeatureStatus = FeatureStatus.PLANNED

    def __post_init__(self) -> None:
        if not self.feature_id.strip():
            raise ValueError("Feature ID cannot be blank")
        if not self.name.strip():
            raise ValueError("Feature name cannot be blank")


class FeatureRegistry:
    _TRANSITIONS: ClassVar[dict[FeatureStatus, FeatureStatus]] = {
        FeatureStatus.PLANNED: FeatureStatus.BUILDING,
        FeatureStatus.BUILDING: FeatureStatus.IMPLEMENTED,
        FeatureStatus.IMPLEMENTED: FeatureStatus.TESTED,
    }

    def __init__(self, features: Iterable[Feature] = ()) -> None:
        self._features: dict[str, Feature] = {}
        for feature in features:
            self.add(feature)

    def add(self, feature: Feature) -> None:
        if feature.feature_id in self._features:
            raise ValueError(f"Duplicate feature ID: {feature.feature_id}")
        self._features[feature.feature_id] = feature

    def get(self, feature_id: str) -> Feature:
        try:
            return self._features[feature_id]
        except KeyError:
            raise KeyError(f"Unknown feature ID: {feature_id}") from None

    def transition(
        self,
        feature_id: str,
        new_status: FeatureStatus,
    ) -> Feature:
        current = self.get(feature_id)
        expected = self._TRANSITIONS.get(current.status)

        if expected != new_status:
            raise ValueError(
                f"Invalid transition: {current.status.value} -> {new_status.value}"
            )

        updated = Feature(
            feature_id=current.feature_id,
            name=current.name,
            category=current.category,
            status=new_status,
        )
        self._features[feature_id] = updated
        return updated

    def validate_inventory(self, require_complete: bool = False) -> None:
        counts = {category: 0 for category in CATEGORY_LIMITS}

        for feature in self._features.values():
            counts[feature.category] += 1

        for category, count in counts.items():
            limit = CATEGORY_LIMITS[category]
            if count > limit:
                raise ValueError(f"{category.value}: {count} features exceeds {limit}")

        if require_complete:
            incomplete = {
                category.value: (counts[category], expected)
                for category, expected in CATEGORY_LIMITS.items()
                if counts[category] != expected
            }
            if incomplete:
                raise ValueError(f"Incomplete feature inventory: {incomplete}")

    def all(self) -> tuple[Feature, ...]:
        return tuple(self._features.values())

    def count(self) -> int:
        return len(self._features)
