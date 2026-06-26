# 📒 Address Book API

A RESTful API for managing addresses with geospatial search capabilities, built with **FastAPI** and **SQLite**.

Users can create, update, delete, and retrieve addresses. Each address includes geographic coordinates (latitude & longitude), and users can search for addresses within a given distance from any location.

---

## Features

- ✅ **Full CRUD** — Create, Read, Update, and Delete addresses
- 🌍 **Geospatial Search** — Find addresses within a given distance from any coordinates using the Haversine formula
- 🔍 **Input Validation** — Strict validation on all fields (coordinate ranges, non-empty strings, whitespace trimming)
- 📄 **Pagination** — Built-in pagination for listing addresses
- 📝 **Auto-generated Docs** — Interactive Swagger UI and ReDoc (no GUI needed)
- 🧪 **Comprehensive Tests** — 20+ test cases covering CRUD, validation, and geospatial queries
- 📋 **Structured Logging** — Consistent, timestamped log output for debugging and monitoring
- ⚡ **Async Architecture** — Fully async database operations using SQLAlchemy + aiosqlite

---

## Tech Stack

| Component         | Library / Tool         | Purpose                                              |
|-------------------|------------------------|------------------------------------------------------|
| **Framework**     | FastAPI                | High-performance async web framework                 |
| **Database**      | SQLite                 | Lightweight, file-based relational database          |
| **ORM**           | SQLAlchemy 2.0 (async) | Database abstraction with async support              |
| **Async Driver**  | aiosqlite              | Non-blocking SQLite access for async FastAPI          |
| **Validation**    | Pydantic v2            | Request/response validation with type safety          |
| **Configuration** | pydantic-settings      | Environment-based app configuration                   |
| **Server**        | Uvicorn                | ASGI server (recommended by FastAPI)                  |
| **Testing**       | pytest + httpx         | Async test suite with in-memory database              |
| **Distance Calc** | math (stdlib)          | Haversine formula — no external dependency needed     |

---

## Project Structure

```
address-book-api/
├── app/
│   ├── __init__.py              # App package marker
│   ├── main.py                  # FastAPI app entry point, lifespan events, middleware
│   ├── config.py                # Application settings via environment variables
│   ├── database.py              # Async SQLAlchemy engine, session factory, DB dependency
│   ├── models.py                # SQLAlchemy ORM model (Address table)
│   ├── schemas.py               # Pydantic request/response schemas with validators
│   ├── crud.py                  # Database CRUD operations (create, read, update, delete, nearby)
│   ├── routers/
│   │   ├── __init__.py
│   │   └── addresses.py         # API route handlers for all address endpoints
│   └── utils/
│       ├── __init__.py
│       └── geolocation.py       # Haversine distance formula & bounding box utility
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Test fixtures (in-memory DB, async client, sample data)
│   └── test_addresses.py        # 20+ test cases for all endpoints
├── requirements.txt             # Python dependencies
├── pytest.ini                   # Pytest async configuration
├── README.md                    # This file
└── .gitignore                   # Git ignore rules
```

**Why this structure?**
- **Separation of concerns**: Models (DB schema), Schemas (API contracts), CRUD (DB operations), Routers (HTTP layer), and Utils (helpers) are in separate modules.
- **Scalability**: New features (e.g., contacts, tags) can be added as new routers/models without touching existing code.
- **Testability**: The DB dependency is easily overridden for testing with an in-memory database.

---

## How to Execute the Application

### Prerequisites

- **Python 3.10 or higher** installed on your system
- **pip** (comes with Python)
- **Git** (for cloning the repository)

### Step-by-Step Setup

Open a terminal and run these exact commands:

**1. Clone the repository:**
```bash
git clone https://github.com/YOUR_USERNAME/address-book-api.git
cd address-book-api
```

**2. Create a virtual environment:**
```bash
python -m venv venv
```

**3. Activate the virtual environment:**

On **Windows**:
```bash
venv\Scripts\activate
```

On **macOS/Linux**:
```bash
source venv/bin/activate
```

**4. Install all dependencies:**
```bash
pip install -r requirements.txt
```

**5. Start the application:**
```bash
uvicorn app.main:app --reload
```

**6. Open the API documentation in your browser:**
```
http://127.0.0.1:8000/docs
```

The `--reload` flag enables auto-reload during development — the server will restart automatically when you edit the code.

### Running the Tests

Stop the running server (Ctrl+C), then run:

```bash
pytest tests/ -v
```

This runs all 20+ test cases against an **in-memory SQLite database** (no test data is written to disk).

---

## API Endpoints

| Method   | Endpoint                       | Description                            | Status Codes       |
|----------|-------------------------------|----------------------------------------|--------------------|
| `GET`    | `/`                            | Health check                           | 200                |
| `POST`   | `/api/v1/addresses/`           | Create a new address                   | 201, 422           |
| `GET`    | `/api/v1/addresses/`           | List all addresses (paginated)         | 200                |
| `GET`    | `/api/v1/addresses/{id}`       | Get a single address by ID             | 200, 404           |
| `PUT`    | `/api/v1/addresses/{id}`       | Update an address (partial update)     | 200, 404, 422      |
| `DELETE` | `/api/v1/addresses/{id}`       | Delete an address                      | 204, 404           |
| `GET`    | `/api/v1/addresses/nearby`     | Find addresses within a given distance | 200, 422           |

### Nearby Search Parameters

| Parameter     | Type  | Required | Description                           |
|---------------|-------|----------|---------------------------------------|
| `latitude`    | float | Yes      | Latitude of the center point (-90 to 90) |
| `longitude`   | float | Yes      | Longitude of the center point (-180 to 180) |
| `distance_km` | float | Yes      | Search radius in kilometers (must be > 0) |

---

## Address Schema

Each address contains the following fields:

| Field       | Type     | Required | Validation Rules                          |
|-------------|----------|----------|-------------------------------------------|
| `street`    | string   | Yes      | 1–255 characters, whitespace trimmed      |
| `city`      | string   | Yes      | 1–100 characters, whitespace trimmed      |
| `state`     | string   | Yes      | 1–100 characters, whitespace trimmed      |
| `zip_code`  | string   | Yes      | 1–20 characters                           |
| `country`   | string   | Yes      | 1–100 characters, whitespace trimmed      |
| `latitude`  | float    | Yes      | Must be between -90 and 90               |
| `longitude` | float    | Yes      | Must be between -180 and 180             |

**Auto-generated fields** (in responses): `id`, `created_at`, `updated_at`

---

## Usage Examples

### Create an Address

```bash
curl -X POST http://127.0.0.1:8000/api/v1/addresses/ \
  -H "Content-Type: application/json" \
  -d '{
    "street": "123 Main Street",
    "city": "New York",
    "state": "NY",
    "zip_code": "10001",
    "country": "USA",
    "latitude": 40.7128,
    "longitude": -74.0060
  }'
```

**Response (201 Created):**
```json
{
  "id": 1,
  "street": "123 Main Street",
  "city": "New York",
  "state": "NY",
  "zip_code": "10001",
  "country": "USA",
  "latitude": 40.7128,
  "longitude": -74.006,
  "created_at": "2025-01-01T12:00:00Z",
  "updated_at": "2025-01-01T12:00:00Z"
}
```

### List All Addresses (with Pagination)

```bash
curl "http://127.0.0.1:8000/api/v1/addresses/?skip=0&limit=10"
```

### Get an Address by ID

```bash
curl http://127.0.0.1:8000/api/v1/addresses/1
```

### Update an Address (Partial Update)

Only the fields you include will be updated:

```bash
curl -X PUT http://127.0.0.1:8000/api/v1/addresses/1 \
  -H "Content-Type: application/json" \
  -d '{
    "city": "Brooklyn",
    "zip_code": "11201"
  }'
```

### Delete an Address

```bash
curl -X DELETE http://127.0.0.1:8000/api/v1/addresses/1
```

**Response: 204 No Content** (empty body on success)

### Find Nearby Addresses

Find all addresses within 20 km of New York City:

```bash
curl "http://127.0.0.1:8000/api/v1/addresses/nearby?latitude=40.7128&longitude=-74.0060&distance_km=20"
```

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "street": "123 Main Street",
    "city": "New York",
    "state": "NY",
    "zip_code": "10001",
    "country": "USA",
    "latitude": 40.7128,
    "longitude": -74.006,
    "created_at": "2025-01-01T12:00:00Z",
    "updated_at": "2025-01-01T12:00:00Z",
    "distance_km": 0.0
  },
  {
    "id": 2,
    "street": "789 Broadway",
    "city": "Newark",
    "state": "NJ",
    "zip_code": "07102",
    "country": "USA",
    "latitude": 40.7357,
    "longitude": -74.1724,
    "created_at": "2025-01-01T12:00:05Z",
    "updated_at": "2025-01-01T12:00:05Z",
    "distance_km": 14.56
  }
]
```

Results are **sorted by distance** (nearest first), and each result includes a `distance_km` field.

---

## Design Decisions & Best Practices

### Architecture
- **Async-first**: The entire application is async — from the FastAPI routes to the SQLAlchemy ORM (via `aiosqlite`). This matches FastAPI's async nature and provides non-blocking database access.
- **Dependency Injection**: The database session is injected into route handlers via FastAPI's `Depends()`, making the code testable and decoupled.
- **Layered structure**: Routers → CRUD → Models. Each layer has a single responsibility.

### Geospatial Search (Nearby)
- Since SQLite doesn't have native geospatial extensions, the nearby search uses a **two-step approach**:
  1. **SQL bounding-box filter** — quickly narrows down candidates using latitude/longitude ranges.
  2. **Haversine formula** — precisely calculates great-circle distance on the filtered set.
- This is efficient for address-book-scale datasets and avoids adding heavy dependencies like PostGIS.

### Validation
- **Pydantic v2 validators** enforce strict rules: latitude (-90 to 90), longitude (-180 to 180), non-empty strings with automatic whitespace trimming.
- Invalid requests return **422 Unprocessable Entity** with detailed error messages.

### Logging
- Structured logging is configured at application startup with consistent format: `timestamp | level | module | message`.
- All CRUD operations and search queries are logged with relevant context (e.g., address ID, search coordinates, number of results).

### Testing
- Tests use an **in-memory SQLite database** for speed and isolation — each test gets a fresh database.
- The async test client (`httpx.AsyncClient`) tests the full HTTP request/response cycle.
- Test coverage includes: success cases, validation errors, 404 handling, pagination, and geospatial edge cases.

---

## License

This project was created as a technical assessment.
