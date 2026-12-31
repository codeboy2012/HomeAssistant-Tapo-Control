"""Extra Tapo switch entities backed by raw camera settings."""

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant

from .tapo.entities import TapoSwitchEntity


def _rawBlock(camData, method: str):
    """Return the first non-empty response of a raw camera config block."""
    if not isinstance(camData, dict):
        return None
    raw = camData.get("raw")
    if not isinstance(raw, dict):
        return None
    value = raw.get(method)
    if isinstance(value, list):
        if len(value) == 0:
            return None
        value = value[0]
    if not value:
        return None
    return value


class TapoRawSettingSwitch(TapoSwitchEntity):
    """Base switch for a boolean setting read from the raw camera config."""

    _raw_method = ""
    _setter = ""

    def _extract(self, block):
        raise NotImplementedError

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def _async_set_setting(self, enabled: bool) -> None:
        result = await self._hass.async_add_executor_job(
            getattr(self._controller, self._setter), enabled
        )
        if not isinstance(result, dict) or result.get("error_code", 0) == 0:
            self._attr_is_on = enabled
            self._attr_state = "on" if enabled else "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        await self._async_set_setting(True)

    async def async_turn_off(self) -> None:
        await self._async_set_setting(False)

    def updateTapo(self, camData):
        block = _rawBlock(camData, self._raw_method)
        value = self._extract(block) if isinstance(block, dict) else None
        if value is None:
            self._attr_is_on = False
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = value == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoCircularRecordingSwitch(TapoRawSettingSwitch):
    """Switch for loop recording (overwrite oldest recordings when SD card is full)."""

    _raw_method = "getCircularRecordingConfig"
    _setter = "setCircularRecordingConfig"

    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self, "Loop Recording", entry, hass, config_entry, "mdi:record-rec"
        )

    def _extract(self, block):
        return block.get("harddisk_manage", {}).get("harddisk", {}).get("loop")


class TapoMediaEncryptionSwitch(TapoRawSettingSwitch):
    """Switch for camera media encryption."""

    _raw_method = "getMediaEncrypt"
    _setter = "setMediaEncrypt"

    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self, "Media Encryption", entry, hass, config_entry, "mdi:lock"
        )

    def _extract(self, block):
        return block.get("cet", {}).get("media_encrypt", {}).get("enabled")


class TapoLineCrossingDetectionSwitch(TapoRawSettingSwitch):
    """Switch for line-crossing detection."""

    _raw_method = "getLinecrossingDetectionConfig"
    _setter = "setLinecrossingDetection"

    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "Line-Crossing Detection",
            entry,
            hass,
            config_entry,
            "mdi:vector-polyline",
        )

    def _extract(self, block):
        return (
            block.get("linecrossing_detection", {})
            .get("detection", {})
            .get("enabled")
        )
