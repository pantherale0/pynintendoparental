"""Tests for the v3 device list / device / settings responses."""

from pynintendoparental.api import Api
from pynintendoparental.const import ENDPOINTS
from pynintendoparental.device import Device

# Shape of a v3 ownedDevice item: no parentalControlSettingState, and the device
# object has no alarmSetting or firmwareVersion. Values are made up.
V3_ITEM = {
    "deviceId": "DEVICE_ID",
    "device": {
        "id": "DEVICE_ID",
        "region": "EUROPE",
        "serialNumber": "XAW00000000000",
        "synchronizedUnlockCode": "0000",
        "extraPlayingTime": None,
        "platformGeneration": "P00",
        "externalNickname": "Test Switch",
        "iconUri": {
            "lightTheme": {
                "small": "https://example.invalid/icon/light/small",
                "middle": "https://example.invalid/icon/light/middle",
            },
            "darkTheme": {
                "small": "https://example.invalid/icon/dark/small",
                "middle": "https://example.invalid/icon/dark/middle",
            },
        },
    },
    "label": "Test Switch",
    "parentalControlSettingStatus": "SYNCHRONIZED",
    "hasNewMonthlySummary": False,
    "hasFirstDailySummary": False,
    "createdAt": 1700000000,
    "primary": True,
}


def test_read_endpoints_use_v3():
    """Nintendo retired the v2 versions of these three."""
    for name in ("get_account_devices", "get_account_device", "get_device_parental_control_setting"):
        assert "/v3/actions/" in ENDPOINTS[name]["url"]


def test_from_device_response_v3(mock_api: Api):
    """A v3 item has no parentalControlSettingState."""
    device = Device.from_device_response(V3_ITEM, mock_api)
    assert device.device_id == "DEVICE_ID"
    assert device.name == "Test Switch"
    assert device.sync_state == ""


async def test_get_extras_without_alarm_setting(mock_api: Api):
    """alarmSetting is gone in v3: alarms count as enabled."""
    device = Device.from_device_response(V3_ITEM, mock_api)
    mock_api.async_get_account_device.return_value = {"json": {"ownedDevice": V3_ITEM}}
    await device._get_extras()  # pylint: disable=protected-access
    assert device.alarms_enabled is True
    assert device.generation == "P00"
