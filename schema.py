from typing import Literal, Optional

from pydantic import BaseModel, Field


class Extracted(BaseModel):
    """Structured data pulled from a messy job post."""

    is_job_post: bool = Field(
        description="True only if the text is actually a job posting."
    )
    job_title: Optional[str] = Field(default=None, description="Role title.")
    company: Optional[str] = Field(default=None, description="Hiring company.")
    location: Optional[str] = Field(default=None, description="City/country, if stated.")
    remote: Optional[bool] = Field(
        default=None, description="True if remote allowed, False if onsite only."
    )
    employment_type: Optional[
        Literal["full_time", "part_time", "contract", "internship", "freelance"]
    ] = Field(default=None, description="Type of employment.")
    salary_min: Optional[int] = Field(default=None, ge=0, description="Min salary, number only.")
    salary_max: Optional[int] = Field(default=None, ge=0, description="Max salary, number only.")
    salary_currency: Optional[str] = Field(
        default=None, description="ISO code such as USD, PKR, EUR."
    )
    experience_years: Optional[int] = Field(
        default=None, ge=0, description="Minimum years of experience."
    )
    skills: list[str] = Field(default_factory=list, description="Required skills; [] if none.")
    application_deadline: Optional[str] = Field(
        default=None, description="Deadline as YYYY-MM-DD if a full date is stated."
    )
