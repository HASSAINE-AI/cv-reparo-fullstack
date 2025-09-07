from pydantic import BaseModel
from typing import List, Optional


class CVContext(BaseModel):
    """Structured context data for CV improvement tasks."""
    target_role: Optional[str] = None
    company_type: Optional[str] = None
    focus_areas: Optional[List[str]] = None
    custom_path: Optional[str] = None
    industry: Optional[str] = None
    experience_level: Optional[str] = None  # e.g., "Junior", "Senior", "Executive"
    preferred_style: Optional[str] = None   # e.g., "Professional", "Creative", "Technical"
