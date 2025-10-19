from pydantic import BaseModel


class CVContext(BaseModel):
    """Structured context data for CV improvement tasks."""

    target_role: str | None = None
    company_type: str | None = None
    focus_areas: list[str] | None = None
    custom_path: str | None = None
    industry: str | None = None
    experience_level: str | None = None  # e.g., "Junior", "Senior", "Executive"
    preferred_style: str | None = None  # e.g., "Professional", "Creative", "Technical"
