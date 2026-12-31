"""Tapo switch entities, part 4."""

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant

from .tapo.entities import TapoSwitchEntity


class TapoIndicatorLedSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self, "Indicator LED", entry, hass, config_entry, "mdi:car-light-high"
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setLEDEnabled,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setLEDEnabled,
            False,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if not camData:
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = camData["led"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoFlipSwitch(TapoSwitchEntity):
    def __init__(
        self,
        entry: dict,
        hass: HomeAssistant,
        config_entry,
        specific_name=None,
        chn_id=None,
    ):
        self.chn_id = chn_id
        self.read_chn_id = str(chn_id) if chn_id else "1"
        TapoSwitchEntity.__init__(
            self,
            f"Flip{" - " + specific_name if specific_name else ""}",
            entry,
            hass,
            config_entry,
            "mdi:flip-vertical",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setImageFlipVertical,
            True,
            [self.chn_id] if self.chn_id else None,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setImageFlipVertical,
            False,
            [self.chn_id] if self.chn_id else None,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if not camData:
            self._attr_state = STATE_UNAVAILABLE
        else:
            flip_value = camData["flip"]
            if isinstance(flip_value, dict):
                flip_value = flip_value.get(self.read_chn_id)
            self._attr_is_on = flip_value == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoAutoTrackSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self, "Auto Track", entry, hass, config_entry, "mdi:radar"
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setAutoTrackTarget,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setAutoTrackTarget,
            False,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if not camData:
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = camData["auto_track"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoPatrolModeSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "Preset Patrol Mode",
            entry,
            hass,
            config_entry,
            "mdi:map-marker-path",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setPatrolStatus,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_is_on = True
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setPatrolStatus,
            False,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_is_on = False
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if (
            not camData
            or camData.get("privacy_mode") == "on"
            or camData.get("patrol_status") is None
        ):
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = camData["patrol_status"] != "idle"
            self._attr_state = "on" if self._attr_is_on else "off"

    @property
    def entity_category(self):
        return None
