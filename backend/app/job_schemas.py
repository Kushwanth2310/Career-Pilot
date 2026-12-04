
from pydantic import BaseModel, ConfigDict


class JobResponse(BaseModel):
    id: int
    external_id: str
    company: str
    title: str
    description: str

    required_skills: list[str]
    preferred_skills: list[str]

    location: str
    work_mode: str

    salary_min: float | None
    salary_max: float | None

    model_config = ConfigDict(from_attributes=True)
