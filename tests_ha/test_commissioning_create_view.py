"""Regression tests for unresolved commissioning creation."""

import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from aiohttp import web

from custom_components import irrigationos
from custom_components.irrigationos import CommissioningCreateView


def _request(monkeypatch, payload, *, admin=True, enabled=True, configured=True,
             binding=True, healthy=True, controllers=1):
    manager = SimpleNamespace(async_create_unresolved_zone=AsyncMock(return_value=True))
    area = SimpleNamespace(slot_number=4, enabled=enabled, configured=configured,
                           binding=object() if binding else None)
    coordinator = SimpleNamespace(
        last_update_success=healthy,
        data=SimpleNamespace(controllers=[SimpleNamespace(areas=[area])] * controllers),
        landscape_intelligence=manager,
    )
    monkeypatch.setattr(irrigationos, "IrrigationOSCoordinator", SimpleNamespace)
    hass = SimpleNamespace(config_entries=SimpleNamespace(
        async_entries=lambda _: [SimpleNamespace(runtime_data=coordinator)],
    ))

    class Request(dict):
        def __init__(self):
            super().__init__(hass_user=SimpleNamespace(is_admin=admin))
            self.app = {"hass": hass}
            self.json = AsyncMock(return_value=payload)

    return Request(), manager


@pytest.mark.parametrize("payload", [
    {}, None, {"area_slot": True, "display_name": "Garden"},
    {"area_slot": 4, "display_name": " "},
    {"area_slot": 4, "display_name": "Garden", "runtime_seconds": 30},
    {"area_slot": 3, "display_name": "Garden"},
])
async def test_invalid_creation(monkeypatch, payload):
    request, manager = _request(monkeypatch, payload)
    with pytest.raises(web.HTTPBadRequest):
        await CommissioningCreateView().post(request)
    manager.async_create_unresolved_zone.assert_not_awaited()


@pytest.mark.parametrize("options,error", [
    ({"admin": False}, web.HTTPForbidden),
    ({"enabled": False}, web.HTTPBadRequest),
    ({"configured": False}, web.HTTPBadRequest),
    ({"binding": False}, web.HTTPBadRequest),
    ({"healthy": False}, web.HTTPServiceUnavailable),
    ({"controllers": 2}, web.HTTPServiceUnavailable),
])
async def test_ineligible_creation(monkeypatch, options, error):
    request, manager = _request(monkeypatch, {"area_slot": 4, "display_name": "Garden"}, **options)
    with pytest.raises(error):
        await CommissioningCreateView().post(request)
    manager.async_create_unresolved_zone.assert_not_awaited()


async def test_create_and_conflict(monkeypatch):
    request, manager = _request(monkeypatch, {"area_slot": 4, "display_name": " Garden "})
    view = CommissioningCreateView()
    response = await view.post(request)
    assert response.status == 200
    assert json.loads(response.text)["display_name"] == "Garden"
    profile = manager.async_create_unresolved_zone.await_args.args[0]
    assert profile.identity.area_slot == 4
    assert not profile.execution_authorized
    assert not profile.live_control_authorized
    assert not profile.landscape_profile.plant_groups
    manager.async_create_unresolved_zone.return_value = False
    with pytest.raises(web.HTTPConflict):
        await view.post(request)
