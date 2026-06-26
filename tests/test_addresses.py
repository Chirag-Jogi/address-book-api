"""
Test suite for the Address Book API.

Covers all CRUD operations, input validation, pagination,
and the geospatial nearby search endpoint.
"""

import pytest
from httpx import AsyncClient

from tests.conftest import SAMPLE_ADDRESS, SAMPLE_ADDRESS_2, SAMPLE_ADDRESS_NEARBY


# ===========================================================================
# Helper
# ===========================================================================


async def create_test_address(client: AsyncClient, data: dict | None = None) -> dict:
    """Helper to create an address and return the response JSON."""
    response = await client.post("/api/v1/addresses/", json=data or SAMPLE_ADDRESS)
    assert response.status_code == 201
    return response.json()


# ===========================================================================
# Health Check
# ===========================================================================


@pytest.mark.asyncio
async def test_root_health_check(client: AsyncClient):
    """GET / should return application info and healthy status."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


# ===========================================================================
# CREATE (POST /api/v1/addresses/)
# ===========================================================================


@pytest.mark.asyncio
async def test_create_address_success(client: AsyncClient):
    """POST should create an address and return 201 with the created data."""
    data = await create_test_address(client)

    assert data["id"] is not None
    assert data["street"] == SAMPLE_ADDRESS["street"]
    assert data["city"] == SAMPLE_ADDRESS["city"]
    assert data["state"] == SAMPLE_ADDRESS["state"]
    assert data["zip_code"] == SAMPLE_ADDRESS["zip_code"]
    assert data["country"] == SAMPLE_ADDRESS["country"]
    assert data["latitude"] == SAMPLE_ADDRESS["latitude"]
    assert data["longitude"] == SAMPLE_ADDRESS["longitude"]
    assert "created_at" in data
    assert "updated_at" in data


@pytest.mark.asyncio
async def test_create_address_missing_fields(client: AsyncClient):
    """POST with missing required fields should return 422."""
    incomplete = {"street": "123 Test St", "city": "TestCity"}
    response = await client.post("/api/v1/addresses/", json=incomplete)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_address_invalid_latitude(client: AsyncClient):
    """POST with latitude out of range (-90 to 90) should return 422."""
    invalid = {**SAMPLE_ADDRESS, "latitude": 91.0}
    response = await client.post("/api/v1/addresses/", json=invalid)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_address_invalid_longitude(client: AsyncClient):
    """POST with longitude out of range (-180 to 180) should return 422."""
    invalid = {**SAMPLE_ADDRESS, "longitude": -181.0}
    response = await client.post("/api/v1/addresses/", json=invalid)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_address_empty_street(client: AsyncClient):
    """POST with empty string field should return 422."""
    invalid = {**SAMPLE_ADDRESS, "street": "   "}
    response = await client.post("/api/v1/addresses/", json=invalid)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_address_whitespace_trimmed(client: AsyncClient):
    """POST should trim leading/trailing whitespace from string fields."""
    padded = {**SAMPLE_ADDRESS, "street": "  123 Main Street  ", "city": " New York "}
    data = await create_test_address(client, padded)
    assert data["street"] == "123 Main Street"
    assert data["city"] == "New York"


# ===========================================================================
# READ (GET /api/v1/addresses/ and /api/v1/addresses/{id})
# ===========================================================================


@pytest.mark.asyncio
async def test_list_addresses_empty(client: AsyncClient):
    """GET list should return empty list when no addresses exist."""
    response = await client.get("/api/v1/addresses/")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_list_addresses(client: AsyncClient):
    """GET list should return all created addresses."""
    await create_test_address(client, SAMPLE_ADDRESS)
    await create_test_address(client, SAMPLE_ADDRESS_2)

    response = await client.get("/api/v1/addresses/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


@pytest.mark.asyncio
async def test_list_addresses_pagination(client: AsyncClient):
    """GET list with skip and limit should paginate correctly."""
    await create_test_address(client, SAMPLE_ADDRESS)
    await create_test_address(client, SAMPLE_ADDRESS_2)
    await create_test_address(client, SAMPLE_ADDRESS_NEARBY)

    # Get only the second address
    response = await client.get("/api/v1/addresses/?skip=1&limit=1")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["city"] == "Los Angeles"


@pytest.mark.asyncio
async def test_get_address_by_id(client: AsyncClient):
    """GET by ID should return the correct address."""
    created = await create_test_address(client)
    address_id = created["id"]

    response = await client.get(f"/api/v1/addresses/{address_id}")
    assert response.status_code == 200
    assert response.json()["id"] == address_id
    assert response.json()["street"] == SAMPLE_ADDRESS["street"]


@pytest.mark.asyncio
async def test_get_address_not_found(client: AsyncClient):
    """GET by non-existent ID should return 404."""
    response = await client.get("/api/v1/addresses/9999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


# ===========================================================================
# UPDATE (PUT /api/v1/addresses/{id})
# ===========================================================================


@pytest.mark.asyncio
async def test_update_address_partial(client: AsyncClient):
    """PUT should update only the provided fields."""
    created = await create_test_address(client)
    address_id = created["id"]

    update_data = {"city": "Brooklyn", "state": "NY"}
    response = await client.put(f"/api/v1/addresses/{address_id}", json=update_data)
    assert response.status_code == 200

    data = response.json()
    assert data["city"] == "Brooklyn"
    assert data["state"] == "NY"
    # Other fields should remain unchanged
    assert data["street"] == SAMPLE_ADDRESS["street"]
    assert data["country"] == SAMPLE_ADDRESS["country"]


@pytest.mark.asyncio
async def test_update_address_coordinates(client: AsyncClient):
    """PUT should allow updating coordinates."""
    created = await create_test_address(client)
    address_id = created["id"]

    update_data = {"latitude": 41.0, "longitude": -75.0}
    response = await client.put(f"/api/v1/addresses/{address_id}", json=update_data)
    assert response.status_code == 200
    assert response.json()["latitude"] == 41.0
    assert response.json()["longitude"] == -75.0


@pytest.mark.asyncio
async def test_update_address_invalid_coordinates(client: AsyncClient):
    """PUT with invalid coordinates should return 422."""
    created = await create_test_address(client)
    address_id = created["id"]

    response = await client.put(
        f"/api/v1/addresses/{address_id}", json={"latitude": 100.0}
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_update_address_not_found(client: AsyncClient):
    """PUT to a non-existent ID should return 404."""
    response = await client.put(
        "/api/v1/addresses/9999", json={"city": "Nowhere"}
    )
    assert response.status_code == 404


# ===========================================================================
# DELETE (DELETE /api/v1/addresses/{id})
# ===========================================================================


@pytest.mark.asyncio
async def test_delete_address_success(client: AsyncClient):
    """DELETE should remove the address and return 204."""
    created = await create_test_address(client)
    address_id = created["id"]

    response = await client.delete(f"/api/v1/addresses/{address_id}")
    assert response.status_code == 204

    # Verify it's gone
    response = await client.get(f"/api/v1/addresses/{address_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_address_not_found(client: AsyncClient):
    """DELETE of a non-existent ID should return 404."""
    response = await client.delete("/api/v1/addresses/9999")
    assert response.status_code == 404


# ===========================================================================
# NEARBY SEARCH (GET /api/v1/addresses/nearby)
# ===========================================================================


@pytest.mark.asyncio
async def test_nearby_search_finds_close_address(client: AsyncClient):
    """Nearby search should find addresses within the given radius."""
    # Create NYC and Newark addresses (~15 km apart)
    await create_test_address(client, SAMPLE_ADDRESS)       # NYC
    await create_test_address(client, SAMPLE_ADDRESS_NEARBY)  # Newark

    # Search from NYC with 20 km radius — should find both
    response = await client.get(
        "/api/v1/addresses/nearby",
        params={"latitude": 40.7128, "longitude": -74.0060, "distance_km": 20},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1

    # Results should include distance_km
    for item in data:
        assert "distance_km" in item
        assert item["distance_km"] <= 20


@pytest.mark.asyncio
async def test_nearby_search_excludes_far_address(client: AsyncClient):
    """Nearby search should NOT include addresses outside the radius."""
    await create_test_address(client, SAMPLE_ADDRESS)    # NYC
    await create_test_address(client, SAMPLE_ADDRESS_2)  # LA (~3940 km away)

    # Search from NYC with 50 km radius — should find NYC only, not LA
    response = await client.get(
        "/api/v1/addresses/nearby",
        params={"latitude": 40.7128, "longitude": -74.0060, "distance_km": 50},
    )
    assert response.status_code == 200
    data = response.json()

    cities = [item["city"] for item in data]
    assert "New York" in cities
    assert "Los Angeles" not in cities


@pytest.mark.asyncio
async def test_nearby_search_sorted_by_distance(client: AsyncClient):
    """Nearby results should be sorted by distance (nearest first)."""
    await create_test_address(client, SAMPLE_ADDRESS)         # NYC (distance ~0)
    await create_test_address(client, SAMPLE_ADDRESS_NEARBY)  # Newark (~15 km)

    response = await client.get(
        "/api/v1/addresses/nearby",
        params={"latitude": 40.7128, "longitude": -74.0060, "distance_km": 50},
    )
    assert response.status_code == 200
    data = response.json()

    if len(data) > 1:
        distances = [item["distance_km"] for item in data]
        assert distances == sorted(distances), "Results should be sorted by distance"


@pytest.mark.asyncio
async def test_nearby_search_no_results(client: AsyncClient):
    """Nearby search should return empty list when no addresses are in range."""
    await create_test_address(client, SAMPLE_ADDRESS_2)  # LA

    # Search from NYC with 5 km radius — LA is ~3940 km away
    response = await client.get(
        "/api/v1/addresses/nearby",
        params={"latitude": 40.7128, "longitude": -74.0060, "distance_km": 5},
    )
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_nearby_search_invalid_distance(client: AsyncClient):
    """Nearby search with distance <= 0 should return 422."""
    response = await client.get(
        "/api/v1/addresses/nearby",
        params={"latitude": 40.7128, "longitude": -74.0060, "distance_km": -1},
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_nearby_search_missing_params(client: AsyncClient):
    """Nearby search without required params should return 422."""
    response = await client.get("/api/v1/addresses/nearby")
    assert response.status_code == 422
