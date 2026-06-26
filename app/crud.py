"""
CRUD (Create, Read, Update, Delete) operations for addresses.

All functions are async and accept a SQLAlchemy AsyncSession.
Business logic is kept thin — validation happens in the Pydantic schemas,
and these functions focus purely on database interactions.
"""

import logging
from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Address
from app.schemas import AddressCreate, AddressUpdate
from app.utils.geolocation import bounding_box, haversine_distance

logger = logging.getLogger(__name__)


async def create_address(db: AsyncSession, address_data: AddressCreate) -> Address:
    """
    Create a new address in the database.

    Args:
        db: Async database session.
        address_data: Validated address data from the request.

    Returns:
        The newly created Address ORM instance with generated id and timestamps.
    """
    new_address = Address(**address_data.model_dump())
    db.add(new_address)
    await db.commit()
    await db.refresh(new_address)
    logger.info("Created address id=%d in '%s, %s'.", new_address.id, new_address.city, new_address.country)
    return new_address


async def get_address(db: AsyncSession, address_id: int) -> Optional[Address]:
    """
    Retrieve a single address by its ID.

    Args:
        db: Async database session.
        address_id: The primary key of the address.

    Returns:
        The Address if found, or None.
    """
    result = await db.execute(select(Address).where(Address.id == address_id))
    return result.scalar_one_or_none()


async def get_all_addresses(
    db: AsyncSession, skip: int = 0, limit: int = 100
) -> Sequence[Address]:
    """
    Retrieve a paginated list of all addresses.

    Args:
        db: Async database session.
        skip: Number of records to skip (for pagination).
        limit: Maximum number of records to return.

    Returns:
        A list of Address instances.
    """
    result = await db.execute(
        select(Address).offset(skip).limit(limit).order_by(Address.id)
    )
    return result.scalars().all()


async def update_address(
    db: AsyncSession, address_id: int, update_data: AddressUpdate
) -> Optional[Address]:
    """
    Update an existing address with partial data.

    Only fields that are explicitly provided (not None) will be updated.

    Args:
        db: Async database session.
        address_id: The primary key of the address to update.
        update_data: Validated update data (partial — None fields are skipped).

    Returns:
        The updated Address if found, or None if the address doesn't exist.
    """
    address = await get_address(db, address_id)
    if address is None:
        logger.warning("Update failed: address id=%d not found.", address_id)
        return None

    # Only update fields that were explicitly set in the request
    update_fields = update_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(address, field, value)

    await db.commit()
    await db.refresh(address)
    logger.info("Updated address id=%d (fields: %s).", address_id, list(update_fields.keys()))
    return address


async def delete_address(db: AsyncSession, address_id: int) -> bool:
    """
    Delete an address by its ID.

    Args:
        db: Async database session.
        address_id: The primary key of the address to delete.

    Returns:
        True if the address was deleted, False if it was not found.
    """
    address = await get_address(db, address_id)
    if address is None:
        logger.warning("Delete failed: address id=%d not found.", address_id)
        return False

    await db.delete(address)
    await db.commit()
    logger.info("Deleted address id=%d.", address_id)
    return True


async def get_addresses_nearby(
    db: AsyncSession,
    latitude: float,
    longitude: float,
    distance_km: float,
) -> list[dict]:
    """
    Find all addresses within a given distance from a reference point.

    Uses a two-step approach for efficiency:
    1. SQL bounding-box filter to narrow down candidates (fast).
    2. Haversine formula in Python for precise distance calculation (accurate).

    Args:
        db: Async database session.
        latitude: Latitude of the reference point.
        longitude: Longitude of the reference point.
        distance_km: Maximum distance in kilometers.

    Returns:
        A list of dicts containing address data and the computed distance,
        sorted by distance (nearest first).
    """
    # Step 1: Bounding box pre-filter in SQL
    min_lat, max_lat, min_lon, max_lon = bounding_box(latitude, longitude, distance_km)

    result = await db.execute(
        select(Address).where(
            Address.latitude.between(min_lat, max_lat),
            Address.longitude.between(min_lon, max_lon),
        )
    )
    candidates = result.scalars().all()

    # Step 2: Precise Haversine filter in Python
    nearby = []
    for addr in candidates:
        dist = haversine_distance(latitude, longitude, addr.latitude, addr.longitude)
        if dist <= distance_km:
            nearby.append({"address": addr, "distance_km": round(dist, 2)})

    # Sort by distance, nearest first
    nearby.sort(key=lambda x: x["distance_km"])

    logger.info(
        "Nearby search: found %d addresses within %.1f km of (%.4f, %.4f).",
        len(nearby), distance_km, latitude, longitude,
    )
    return nearby
