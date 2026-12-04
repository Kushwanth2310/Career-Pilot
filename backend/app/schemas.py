
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator
)


# -----------------------------------------
# Candidate schemas
# -----------------------------------------

class CandidateCreate(BaseModel):
    name: str
    email: EmailStr


class CandidateResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


# -----------------------------------------
# Resume profile schemas
# -----------------------------------------

class EducationItem(BaseModel):
    degree: str | None = None
    institution: str | None = None
    graduation_year: str | int | None = None
    field_of_study: str | None = None

    @field_validator("graduation_year", mode="before")
    @classmethod
    def normalize_graduation_year(cls, value):
        if value is None:
            return None
        return str(value)


class ExperienceItem(BaseModel):
    job_title: str | None = None
    company: str | None = None
    duration: str | None = None
    description: str | None = None


class ProjectItem(BaseModel):
    name: str | None = None
    technologies: list[str] = Field(default_factory=list)
    description: str | None = None


class CandidateProfile(BaseModel):
    skills: list[str] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)


# -----------------------------------------
# Resume response schemas
# -----------------------------------------

class ResumeResponse(BaseModel):
    id: int
    candidate_id: int
    file_name: str
    parsed_data: CandidateProfile | None = None

    model_config = ConfigDict(from_attributes=True)


class CandidateProfileResponse(BaseModel):
    candidate_id: int
    candidate_name: str
    candidate_email: EmailStr
    resume_id: int
    profile: CandidateProfile


# -----------------------------------------
# Preference schemas
# -----------------------------------------

WorkMode = Literal["Remote", "Hybrid", "On-site"]


class PreferenceCreate(BaseModel):
    target_roles: list[str] = Field(default_factory=list)
    preferred_locations: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    excluded_skills: list[str] = Field(default_factory=list)

    work_mode: WorkMode | None = None
    minimum_salary: float | None = Field(default=None, ge=0)

    @field_validator(
        "target_roles",
        "preferred_locations",
        "preferred_skills",
        "excluded_skills"
    )
    @classmethod
    def clean_string_lists(cls, values):
        cleaned = []

        for value in values:
            item = value.strip()

            if not item:
                raise ValueError("List values cannot be empty")

            cleaned.append(item)

        return cleaned

    @field_validator("work_mode", mode="before")
    @classmethod
    def normalize_work_mode(cls, value):
        if value is None:
            return None

        normalized = value.strip().lower()

        allowed_modes = {
            "remote": "Remote",
            "hybrid": "Hybrid",
            "on-site": "On-site",
            "onsite": "On-site"
        }

        if normalized not in allowed_modes:
            raise ValueError(
                "Work mode must be Remote, Hybrid or On-site"
            )

        return allowed_modes[normalized]


class PreferenceUpdate(BaseModel):
    target_roles: list[str] | None = None
    preferred_locations: list[str] | None = None
    preferred_skills: list[str] | None = None
    excluded_skills: list[str] | None = None

    work_mode: WorkMode | None = None
    minimum_salary: float | None = Field(default=None, ge=0)

    @field_validator(
        "target_roles",
        "preferred_locations",
        "preferred_skills",
        "excluded_skills"
    )
    @classmethod
    def clean_string_lists(cls, values):
        if values is None:
            return None

        cleaned = []

        for value in values:
            item = value.strip()

            if not item:
                raise ValueError("List values cannot be empty")

            cleaned.append(item)

        return cleaned

    @field_validator("work_mode", mode="before")
    @classmethod
    def normalize_work_mode(cls, value):
        if value is None:
            return None

        normalized = value.strip().lower()

        allowed_modes = {
            "remote": "Remote",
            "hybrid": "Hybrid",
            "on-site": "On-site",
            "onsite": "On-site"
        }

        if normalized not in allowed_modes:
            raise ValueError(
                "Work mode must be Remote, Hybrid or On-site"
            )

        return allowed_modes[normalized]


class PreferenceResponse(BaseModel):
    id: int
    candidate_id: int

    target_roles: list[str]
    preferred_locations: list[str]
    preferred_skills: list[str]
    excluded_skills: list[str]

    work_mode: str | None
    minimum_salary: float | None

    model_config = ConfigDict(from_attributes=True)
