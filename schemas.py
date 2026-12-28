from pydantic import BaseModel, EmailStr, Field
from typing import Literal

class BootstrapIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    phone: str | None = None
    password: str = Field(min_length=12, max_length=128)

class RegisterIn(BootstrapIn):
    role: Literal["candidate", "company"]

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class JobIn(BaseModel):
    title: str
    description: str
    location: str
    contract_type: str
    vacancies: int = Field(ge=1, le=10000)
    salary_min: int | None = None
    salary_max: int | None = None
    requirements: str | None = None

class CandidateIn(BaseModel):
    city: str | None = None
    target_job: str | None = None
    skills: str | None = None
    experience: str | None = None
    education: str | None = None
    bio: str | None = None
    personality_answers: dict | None = None

class CompanyIn(BaseModel):
    legal_name: str
    registration_number: str | None = None
    sector: str | None = None
    city: str | None = None
    address: str | None = None
    website: str | None = None
    description: str | None = None
    contact_person: str | None = None
