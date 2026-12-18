from datetime import date
from typing import Annotated, Literal
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    HttpUrl,
    model_validator,
    ConfigDict
)

ShortText = Annotated[str, Field(min_length=1, max_length=200)]
PositiveId = Annotated[int, Field(gt=0)]

EmploymentType = Literal["Internship", "Entry-level"]
WorkplaceType = Literal["On-site", "Hybrid", "Remote"]
ApplicationMethod = Literal["internal", "external"]


class InputModel(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )


class CompanyRegister(InputModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    company_name: ShortText


class CompanyUpdate(InputModel):
    company_name: ShortText
    description: str | None = Field(default=None, max_length=5000)
    website: HttpUrl | None = None
    location: str | None = Field(default=None, max_length=150)


class JobSkill(InputModel):
    skill_id: PositiveId
    is_required: bool = True
    importance: int = Field(default=1, ge=1, le=5)


class JobInput(InputModel):
    title: ShortText
    description: str = Field(min_length=10, max_length=12000)
    location: str | None = Field(default=None, max_length=150)
    employment_type: EmploymentType
    workplace_type: WorkplaceType | None = None
    application_method: ApplicationMethod = "internal"
    application_url: HttpUrl | None = None
    deadline: date | None = None
    skills: list[JobSkill] = Field(min_length=1, max_length=40)

    @model_validator(mode="after")
    def check_job(self):
        if self.application_method == "external" and not self.application_url:
            raise ValueError("External application requires a URL.")

        if len({s.skill_id for s in self.skills}) != len(self.skills):
            raise ValueError("Duplicate skills are not allowed.")

        return self


class ExternalJobInput(JobInput):
    company_name: ShortText
    application_method: Literal["external"] = "external"
    application_url: HttpUrl


class SimulationInput(InputModel):
    skill_ids: list[PositiveId] = Field(max_length=40)


class TrackInput(InputModel):
    status: Literal["saved", "planned", "applied"] = "saved"
    notes: str | None = Field(default=None, max_length=3000)
    cv_source: Literal["uploaded", "generated"] | None = None


class StudentApplicationUpdate(InputModel):
    status: Literal[
        "saved",
        "planned",
        "applied",
        "under review",
        "interview",
        "rejected",
        "offer received",
        "withdrawn"
    ] | None = None

    notes: str | None = Field(default=None, max_length=3000)


class CompanyApplicationUpdate(InputModel):
    status: Literal[
        "under review",
        "interview",
        "rejected",
        "offer received"
    ]


class CVContent(InputModel):
    full_name: str = Field(min_length=1, max_length=150)
    email: EmailStr
    education: str = Field(default="", max_length=2500)
    summary: str = Field(default="", max_length=2500)
    skills: str = Field(default="", max_length=2500)
    experience: str = Field(default="", max_length=4500)
    projects: str = Field(default="", max_length=4500)
    template: Literal["classic", "modern"] = "classic"