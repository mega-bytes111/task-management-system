from datetime import datetime

import pytest
import pytest_asyncio
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

import priority_service
from priority_service import check_priority


pytestmark = pytest.mark.asyncio


@pytest_asyncio.fixture
async def client():
    # Har test ke liye fresh application.
    app = web.Application(client_max_size=1024)
    app.router.add_post("/check-priority/", check_priority)

    async with TestClient(TestServer(app)) as test_client:
        yield test_client


@pytest.fixture
def fixed_today(monkeypatch):
    # Service ko test ke dauraan 20 July 2026 ki date dikhayenge.
    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 7, 20, 12, 0, 0, tzinfo=tz)

    monkeypatch.setattr(priority_service, "datetime", FixedDateTime)


async def test_null_deadline(client):
    response = await client.post(
        "/check-priority/",
        json={"deadline": None},
    )

    assert response.status == 200
    assert await response.json() == {"priority": "No deadline"}


async def test_missing_deadline(client):
    response = await client.post(
        "/check-priority/",
        json={},
    )

    assert response.status == 200
    assert await response.json() == {"priority": "No deadline"}


async def test_invalid_date(client):
    response = await client.post(
        "/check-priority/",
        json={"deadline": "not-a-date"},
    )

    assert response.status == 400
    assert await response.json() == {"error": "Invalid deadline date"}


async def test_non_string_deadline(client):
    response = await client.post(
        "/check-priority/",
        json={"deadline": 123},
    )

    assert response.status == 400
    assert await response.json() == {
        "error": "Deadline must be a date string"
    }


async def test_list_instead_of_json_object(client):
    response = await client.post(
        "/check-priority/",
        json=["2026-12-28"],
    )

    assert response.status == 400
    assert await response.json() == {"error": "Expected a JSON object"}


@pytest.mark.parametrize(
    ("deadline", "expected_priority"),
    [
        ("2026-07-19", "Urgent"),  # Past
        ("2026-07-20", "Urgent"),  # Today
        ("2026-07-21", "High"),    # 1 day away
        ("2026-07-23", "High"),    # 3 days away
        ("2026-07-24", "Normal"),  # 4 days away
    ],
)
async def test_deadline_priority(client, fixed_today, deadline, expected_priority):
    response = await client.post(
        "/check-priority/",
        json={"deadline": deadline},
    )

    assert response.status == 200
    assert await response.json() == {"priority": expected_priority}