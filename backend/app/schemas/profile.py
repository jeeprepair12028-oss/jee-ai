from datetime import datetime
from enum import StrEnum
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class AcademicStage(StrEnum):
    CLASS_9 = "class_9"
    CLASS_10 = "class_10"
    CLASS_11 = "class_11"
    CLASS_12 = "class_12"
    DROPPER = "dropper"
    OTHER = "other"


class ExamCode(StrEnum):
    JEE_MAIN = "JEE_MAIN"
    JEE_ADVANCED = "JEE_ADVANCED"


def validate_timezone(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("Timezone cannot be blank")
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError) as error:
        raise ValueError("Timezone must be a valid IANA timezone") from error
    return value


class ProfileCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str | None = Field(default=None, max_length=80)
    academic_stage: AcademicStage
    target_year: int = Field(ge=2026, le=2100)
    timezone: str = Field(default="Asia/Kolkata", min_length=1, max_length=64)

    @field_validator("display_name")
    @classmethod
    def normalize_display_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("timezone")
    @classmethod
    def normalize_timezone(cls, value: str) -> str:
        return validate_timezone(value)


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str | None = Field(default=None, max_length=80)
    academic_stage: AcademicStage | None = None
    target_year: int | None = Field(default=None, ge=2026, le=2100)
    timezone: str | None = Field(default=None, min_length=1, max_length=64)

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be supplied")
        for field_name in ("academic_stage", "target_year", "timezone"):
            if (
                field_name in self.model_fields_set
                and getattr(self, field_name) is None
            ):
                raise ValueError(f"{field_name} cannot be null")
        return self

    @field_validator("display_name")
    @classmethod
    def normalize_display_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("timezone")
    @classmethod
    def normalize_timezone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return validate_timezone(value)


class ProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    display_name: str | None
    academic_stage: AcademicStage
    target_year: int
    timezone: str
    created_at: datetime
    updated_at: datetime


class ExamTargetCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    exam_code: ExamCode
    target_year: int | None = Field(default=None, ge=2026, le=2100)


class ExamTargetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    profile_id: int
    exam_code: ExamCode
    target_year: int
    created_at: datetime
