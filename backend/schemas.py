
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: str

    model_config = ConfigDict(from_attributes=True)


# =========================
# AUTHENTICATION RESPONSE
# =========================

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class StudentProfileResponse(BaseModel):
    id: int
    full_name: str
    university: str | None = None
    degree_program: str | None = None
    graduation_year: int | None = None

    model_config = ConfigDict(from_attributes=True)


class StudentProfileUpdate(BaseModel):
    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    university: str | None = Field(
        default=None,
        max_length=200
    )

    degree_program: str | None = Field(
        default=None,
        max_length=150
    )

    graduation_year: int | None = Field(
        default=None,
        ge=2000,
        le=2100
    )

    bio: str | None = Field(
        default=None,
        max_length=2000
    )

    allow_company_view: bool | None = None


# =========================
# STUDENT SKILL MANAGEMENT
# =========================

from typing import Literal


class StudentSkillCreate(BaseModel):
    skill_id: int = Field(gt=0)

    proficiency_level: Literal[
        "Beginner",
        "Intermediate",
        "Advanced"
    ]


class StudentSkillResponse(BaseModel):
    id: int
    skill_id: int
    skill_name: str
    category: str | None = None
    proficiency_level: str
    is_self_reported: bool


# =========================
# SKILL EVIDENCE
# =========================

from typing import Literal


class SkillEvidenceCreate(BaseModel):
    evidence_type: Literal[
        "Project",
        "Certificate",
        "GitHub"
    ]

    title: str = Field(min_length=2, max_length=200)

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    evidence_url: str | None = Field(
        default=None,
        max_length=500
    )


class StudentSkillUpdate(BaseModel):
    proficiency_level: Literal[
        "Beginner",
        "Intermediate",
        "Advanced"
    ]