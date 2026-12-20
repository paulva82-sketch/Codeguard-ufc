from typing import Optional
from pydantic import BaseModel, Field

class ExtractedField(BaseModel):
    value: Optional[str] = Field(
        default=None,
        description="The extracted value, or null if missing/ambiguous in the text."
    )
    source_quote: Optional[str] = Field(
        default=None,
        description="Exact verbatim quote from the note supporting this value."
    )

class FacilityNoteExtraction(BaseModel):
    occupancy_type: ExtractedField = Field(
        description="Occupancy classification (e.g., Business, Assembly, Storage, Industrial, Lodging)."
    )
    sprinklered: Optional[bool] = Field(
        default=None,
        description="True if explicitly fully sprinklered, False if explicitly unsprinklered, null if unstated."
    )
    sprinkler_quote: Optional[str] = Field(
        default=None,
        description="Exact quote mentioning sprinkler status, if present."
    )
    max_travel_distance_ft: Optional[float] = Field(
        default=None,
        description="Maximum egress travel distance in feet, or null if not explicitly stated."
    )
    travel_distance_quote: Optional[str] = Field(
        default=None,
        description="Exact quote mentioning travel distance, if present."
    )
    dead_end_corridor_ft: Optional[float] = Field(
        default=None,
        description="Dead-end corridor length in feet, or null if not stated."
    )
    corridor_quote: Optional[str] = Field(
        default=None,
        description="Exact quote mentioning dead-end corridor length, if present."
    )
