from pydantic import BaseModel, ConfigDict, Field


class PrerequisiteCreate(BaseModel):
    prerequisite_concept_id: int = Field(gt=0)


class ConceptGraphNodeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    topic_id: int
    code: str
    name: str


class ConceptGraphRead(BaseModel):
    concept_id: int
    related_concepts: list[ConceptGraphNodeRead]


class PrerequisiteMutationRead(BaseModel):
    concept_id: int
    prerequisite_concept_id: int
    created: bool
    message: str


class PrerequisiteRemovalRead(BaseModel):
    concept_id: int
    prerequisite_concept_id: int
    removed: bool
