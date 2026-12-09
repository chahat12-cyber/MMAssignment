import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app
from app.database import get_db
from app.auth import get_user, User

class EmptyResult:
    def mappings(self):
        return self

    def all(self):
        return []

class DbStub:
    def __init__(self):
        self.calls = []

    async def execute(self, query, params):
        self.calls.append((str(query), params))
        return EmptyResult()

async def default_db():
    yield DbStub()

@pytest.fixture(autouse=True)
def overrides():
    previous_overrides = app.dependency_overrides.copy()
    app.dependency_overrides.clear()
    app.dependency_overrides[get_user] = lambda: User("admin", "admin", None, "admin")
    app.dependency_overrides[get_db] = default_db
    yield
    app.dependency_overrides.clear()
    app.dependency_overrides.update(previous_overrides)

@pytest.mark.asyncio
async def test_invalid_sort_column_returns_400():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/sales/transactions?sort_by=password")
    assert response.status_code == 400
    assert response.json()["error"]["status"] == 400

@pytest.mark.asyncio
async def test_invalid_page_returns_422():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/sales/transactions?page=0")
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_missing_bearer_returns_401():
    app.dependency_overrides.pop(get_user, None)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/sales/summary")
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_north_manager_cannot_request_west_summary():
    app.dependency_overrides[get_user] = lambda: User(
        "north_mgr", "regional_manager", "North", "north123"
    )
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get(
            "/api/v1/sales/summary?report_date=2026-12-06&region=West"
        )
    assert response.status_code == 403
    assert response.json() == {
        "error": {
            "status": 403,
            "message": "Regional managers may only access their own region",
        }
    }

@pytest.mark.asyncio
async def test_north_manager_summary_is_filtered_to_north():
    db = DbStub()

    async def north_db():
        yield db

    app.dependency_overrides[get_user] = lambda: User(
        "north_mgr", "regional_manager", "North", "north123"
    )
    app.dependency_overrides[get_db] = north_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/sales/summary?report_date=2026-12-06")

    assert response.status_code == 200
    assert db.calls[0][1]["region"] == "North"
    assert db.calls[0][1]["mtd_start"].isoformat() == "2026-12-01"
    assert db.calls[0][1]["lmtd_start"].isoformat() == "2026-11-01"
    assert db.calls[0][1]["lmtd_end"].isoformat() == "2026-11-06"
