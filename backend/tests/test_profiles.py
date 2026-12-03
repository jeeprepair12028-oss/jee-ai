import pytest
from pydantic import ValidationError

from app.schemas.profile import ProfileCreate, ProfileUpdate


def create_profile(request):
    return request(
        "POST",
        "/api/v1/profiles",
        json={
            "display_name": "  JEE Learner  ",
            "academic_stage": "class_11",
            "target_year": 2028,
        },
    )


def test_profile_create_read_and_duplicate(test_environment):
    request = test_environment["request"]

    created = create_profile(request)
    assert created.status_code == 201
    assert created.json()["display_name"] == "JEE Learner"
    assert created.json()["academic_stage"] == "class_11"
    assert created.json()["timezone"] == "Asia/Kolkata"

    profile_id = created.json()["id"]
    fetched = request("GET", f"/api/v1/profiles/{profile_id}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == profile_id

    duplicate = create_profile(request)
    assert duplicate.status_code == 409


def test_profile_missing_returns_404(test_environment):
    response = test_environment["request"](
        "GET",
        "/api/v1/profiles/9999",
    )
    assert response.status_code == 404


def test_profile_update_and_clear_display_name(test_environment):
    request = test_environment["request"]
    created = create_profile(request)
    profile_id = created.json()["id"]

    updated = request(
        "PATCH",
        f"/api/v1/profiles/{profile_id}",
        json={
            "academic_stage": "class_12",
            "display_name": None,
        },
    )

    assert updated.status_code == 200
    assert updated.json()["academic_stage"] == "class_12"
    assert updated.json()["display_name"] is None


def test_profile_update_rejects_empty_or_null_required_fields():
    with pytest.raises(ValidationError):
        ProfileUpdate()

    with pytest.raises(ValidationError):
        ProfileUpdate(target_year=None)


def test_profile_create_rejects_invalid_timezone(test_environment):
    response = test_environment["request"](
        "POST",
        "/api/v1/profiles",
        json={
            "academic_stage": "class_11",
            "target_year": 2028,
            "timezone": "Not/A_Timezone",
        },
    )
    assert response.status_code == 422


def test_exam_target_default_year_list_duplicate_and_delete(test_environment):
    request = test_environment["request"]
    profile = create_profile(request)
    profile_id = profile.json()["id"]

    created = request(
        "POST",
        f"/api/v1/profiles/{profile_id}/exam-targets",
        json={"exam_code": "JEE_MAIN"},
    )
    assert created.status_code == 201
    assert created.json()["target_year"] == 2028

    target_id = created.json()["id"]

    advanced = request(
        "POST",
        f"/api/v1/profiles/{profile_id}/exam-targets",
        json={
            "exam_code": "JEE_ADVANCED",
            "target_year": 2029,
        },
    )
    assert advanced.status_code == 201
    assert advanced.json()["target_year"] == 2029

    duplicate = request(
        "POST",
        f"/api/v1/profiles/{profile_id}/exam-targets",
        json={"exam_code": "JEE_MAIN", "target_year": 2028},
    )
    assert duplicate.status_code == 409

    listing = request(
        "GET",
        f"/api/v1/profiles/{profile_id}/exam-targets",
    )
    assert listing.status_code == 200
    assert len(listing.json()) == 2

    deleted = request(
        "DELETE",
        f"/api/v1/profiles/{profile_id}/exam-targets/{target_id}",
    )
    assert deleted.status_code == 204

    missing = request(
        "DELETE",
        f"/api/v1/profiles/{profile_id}/exam-targets/{target_id}",
    )
    assert missing.status_code == 404


def test_exam_target_for_missing_profile_returns_404(test_environment):
    response = test_environment["request"](
        "POST",
        "/api/v1/profiles/9999/exam-targets",
        json={"exam_code": "JEE_MAIN"},
    )
    assert response.status_code == 404


def test_profile_create_rejects_invalid_stage_and_year(test_environment):
    request = test_environment["request"]

    invalid_stage = request(
        "POST",
        "/api/v1/profiles",
        json={"academic_stage": "class_8", "target_year": 2028},
    )
    invalid_year = request(
        "POST",
        "/api/v1/profiles",
        json={"academic_stage": "class_11", "target_year": 2101},
    )

    assert invalid_stage.status_code == 422
    assert invalid_year.status_code == 422


def test_profile_schema_normalizes_optional_name():
    profile = ProfileCreate(
        academic_stage="class_11",
        target_year=2028,
        display_name="   ",
    )
    assert profile.display_name is None
