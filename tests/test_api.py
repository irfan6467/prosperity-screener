import pytest
from httpx import AsyncClient

from api.main import app
from risk.kill_switch import KillSwitch


@pytest.mark.anyio
async def test_health():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200


@pytest.mark.anyio
async def test_vault_status_nav():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/vault/status")
    assert response.json()["nav"] == 3500


@pytest.mark.anyio
async def test_orders_place_kill_switch_403():
    KillSwitch().reset()
    KillSwitch().update_pnl(-176, 0)
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/orders/place", json={"symbol": "ABC", "qty": 1, "price": 100, "side": "B"})
    assert response.status_code == 403
    KillSwitch().reset()


@pytest.mark.anyio
async def test_engines_returns_12():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/screener/engines")
    assert len(response.json()) == 12
