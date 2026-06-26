"""
Pydantic schemas for request validation and response serialization.

These schemas enforce strict validation rules on all incoming data
and define the shape of API responses.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------


class AddressCreate(BaseModel):
    """
    Schema for creating a new address.

    All fields are required. Coordinates must be valid geographic values.
    """

    street: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Street address (e.g., '123 Main St')",
        examples=["123 Main St"],
    )
    city: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="City name",
        examples=["New York"],
    )
    state: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="State or province",
        examples=["NY"],
    )
    zip_code: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Postal / ZIP code",
        examples=["10001"],
    )
    country: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Country name",
        examples=["USA"],
    )
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        description="Latitude coordinate (-90 to 90)",
        examples=[40.7128],
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        description="Longitude coordinate (-180 to 180)",
        examples=[-74.0060],
    )

    @field_validator("street", "city", "state", "zip_code", "country", mode="before")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        """Strip leading/trailing whitespace from string fields."""
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                raise ValueError("Field cannot be empty or contain only whitespace.")
            return stripped
        return value


class AddressUpdate(BaseModel):
    """
    Schema for updating an existing address.

    All fields are optional — only provided fields will be updated (partial update).
    """

    street: Optional[str] = Field(
        None, min_length=1, max_length=255, description="Street address"
    )
    city: Optional[str] = Field(
        None, min_length=1, max_length=100, description="City name"
    )
    state: Optional[str] = Field(
        None, min_length=1, max_length=100, description="State or province"
    )
    zip_code: Optional[str] = Field(
        None, min_length=1, max_length=20, description="Postal / ZIP code"
    )
    country: Optional[str] = Field(
        None, min_length=1, max_length=100, description="Country name"
    )
    latitude: Optional[float] = Field(
        None, ge=-90, le=90, description="Latitude (-90 to 90)"
    )
    longitude: Optional[float] = Field(
        None, ge=-180, le=180, description="Longitude (-180 to 180)"
    )

    @field_validator("street", "city", "state", "zip_code", "country", mode="before")
    @classmethod
    def strip_whitespace(cls, value: Optional[str]) -> Optional[str]:
        """Strip leading/trailing whitespace from string fields."""
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                raise ValueError("Field cannot be empty or contain only whitespace.")
            return stripped
        return value


# ---------------------------------------------------------------------------
# Response Schemas
# ---------------------------------------------------------------------------


class AddressResponse(BaseModel):
    """
    Schema for address responses returned by the API.

    Includes all address fields plus the auto-generated id and timestamps.
    """

    id: int
    street: str
    city: str
    state: str
    zip_code: str
    country: str
    latitude: float
    longitude: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AddressWithDistance(AddressResponse):
    """
    Extended address response that includes the distance from the query point.

    Used in the nearby search endpoint.
    """

    distance_km: float = Field(
        ..., description="Distance from the query point in kilometers"
    )
