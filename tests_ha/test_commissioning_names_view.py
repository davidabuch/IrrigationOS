"""Tests for the descriptive commissioning HTTP interface."""

from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from aiohttp import web

from custom_components.irrigationos import CommissioningNamesView


@pytest.mark.parametrize("method", ["get", "post"])
async def test_non_admin_cannot_access_names(method):
    view = CommissioningNamesView()
    request = {"hass_user": SimpleNamespace(is_admin=False)}
    with pytest.raises(web.HTTPForbidden):
        await getattr(view, method)(request)


@pytest.mark.parametrize("payload", [
    None,
    {},
    {"property_id": "p", "zone_id": "z", "expected_name": "Old",
     "display_name": "New", "runtime_seconds": 60},
    {"property_id": "p", "zone_id": "z", "expected_name": "Old",
     "display_name": 123},
])
async def test_invalid_payload_rejected(payload):
    class Request(dict):
        json = AsyncMock(return_value=payload)

    request = Request(hass_user=SimpleNamespace(is_admin=True))
    with pytest.raises(web.HTTPBadRequest):
        await CommissioningNamesView().post(request)


async def test_stale_and_successful_edits(monkeypatch):
    class Request(dict):
        json = AsyncMock(return_value={
            "property_id": "p", "zone_id": "z",
            "expected_name": "Old", "display_name": "New",
        })

    manager = SimpleNamespace(
        async_rename_zone=AsyncMock(return_value=False),
        get_zone=lambda *_: SimpleNamespace(display_name="New"),
    )
    monkeypatch.setattr(CommissioningNamesView, "_manager", staticmethod(lambda _: manager))
    request = Request(hass_user=SimpleNamespace(is_admin=True))
    view = CommissioningNamesView()
    with pytest.raises(web.HTTPConflict):
        await view.post(request)
    manager.async_rename_zone.return_value = True
    response = await view.post(request)
    assert response.status == 200
    assert response.text == '{"display_name":"New"}' or response.text == '{"display_name": "New"}'
    manager.async_rename_zone.assert_awaited_with(
        property_id="p", zone_id="z", expected_name="Old", display_name="New",
    )
