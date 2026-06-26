"""
Address API endpoints.

Provides RESTful CRUD operations for addresses and a geospatial
nearby search endpoint. All endpoints are grouped under the
'/api/v1/addresses' prefix.
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import crud
from app.database import get_db
from app.schemas import (
    AddressCreate,
    AddressResponse,
    AddressUpdate,
    AddressWithDistance,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/addresses",
    tags=["Addresses"],
)

# Type alias for the database session dependency
DbSession = Annotated[AsyncSession, Depends(get_db)]


# ---------------------------------------------------------------------------
# Nearby search — defined BEFORE /{address_id} to avoid route conflicts
# ---------------------------------------------------------------------------


@router.get(
    "/nearby",
    response_model=list[AddressWithDistance],
    summary="Find addresses within a distance",
    description=(
        "Retrieve all addresses that are within a given distance (in kilometers) "
        "from the specified latitude and longitude coordinates."
    ),
)
async def find_nearby_addresses(
    db: DbSession,
    latitude: float = Query(
        ..., ge=-90, le=90, description="Latitude of the center point"
    ),
    longitude: float = Query(
        ..., ge=-180, le=180, description="Longitude of the center point"
    ),
    distance_km: float = Query(
        ..., gt=0, description="Search radius in kilometers (must be > 0)"
    ),
) -> list[AddressWithDistance]:
    """
    Find all addresses within a specified distance from a location.

    The search uses a bounding-box pre-filter for performance,
    followed by the Haversine formula for accurate distance calculation.
    Results are sorted by distance (nearest first).
    """
    logger.info(
        "Nearby search request: lat=%.4f, lon=%.4f, radius=%.1f km",
        latitude, longitude, distance_km,
    )

    results = await crud.get_addresses_nearby(db, latitude, longitude, distance_km)

    return [
        AddressWithDistance.model_validate(
            {**AddressResponse.model_validate(item["address"]).model_dump(), "distance_km": item["distance_km"]}
        )
        for item in results
    ]


# ---------------------------------------------------------------------------
# Standard CRUD endpoints
# ---------------------------------------------------------------------------


@router.post(
    "/",
    response_model=AddressResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new address",
    description="Create a new address entry with all required fields including coordinates.",
)
async def create_address(address_data: AddressCreate, db: DbSession) -> AddressResponse:
    """
    Create a new address in the address book.

    The address is validated and saved to the database. Coordinates
    (latitude & longitude) are required and must be valid geographic values.
    """
    logger.info("Creating new address in '%s, %s'.", address_data.city, address_data.country)
    new_address = await crud.create_address(db, address_data)
    return AddressResponse.model_validate(new_address)


@router.get(
    "/",
    response_model=list[AddressResponse],
    summary="List all addresses",
    description="Retrieve a paginated list of all addresses in the address book.",
)
async def list_addresses(
    db: DbSession,
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
) -> list[AddressResponse]:
    """
    List all addresses with optional pagination.

    - **skip**: Number of records to skip (default: 0).
    - **limit**: Maximum records to return (default: 100, max: 1000).
    """
    addresses = await crud.get_all_addresses(db, skip=skip, limit=limit)
    return [AddressResponse.model_validate(addr) for addr in addresses]


@router.get(
    "/{address_id}",
    response_model=AddressResponse,
    summary="Get an address by ID",
    description="Retrieve a single address by its unique identifier.",
)
async def get_address(address_id: int, db: DbSession) -> AddressResponse:
    """
    Retrieve a specific address by its ID.

    Raises a 404 error if the address is not found.
    """
    address = await crud.get_address(db, address_id)
    if address is None:
        logger.warning("Address id=%d not found.", address_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with id {address_id} not found.",
        )
    return AddressResponse.model_validate(address)


@router.put(
    "/{address_id}",
    response_model=AddressResponse,
    summary="Update an address",
    description="Update an existing address. Only provided fields will be modified (partial update).",
)
async def update_address(
    address_id: int, update_data: AddressUpdate, db: DbSession
) -> AddressResponse:
    """
    Update an existing address with partial data.

    Only fields included in the request body will be updated.
    Omitted fields will remain unchanged.
    Raises a 404 error if the address is not found.
    """
    updated = await crud.update_address(db, address_id, update_data)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with id {address_id} not found.",
        )
    return AddressResponse.model_validate(updated)


@router.delete(
    "/{address_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an address",
    description="Permanently delete an address from the address book.",
)
async def delete_address(address_id: int, db: DbSession) -> None:
    """
    Delete an address by its ID.

    Returns 204 No Content on success.
    Raises a 404 error if the address is not found.
    """
    deleted = await crud.delete_address(db, address_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Address with id {address_id} not found.",
        )
