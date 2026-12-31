"""Tapo switch entities, part 2."""

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant

from .tapo.entities import TapoSwitchEntity


class TapoMicrophoneNoiseCancellationSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "Microphone - Noise Cancellation",
            entry,
            hass,
            config_entry,
            "mdi:microphone-settings",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setMicrophone, None, None, True
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setMicrophone,
            None,
            None,
            False,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if not camData or "microphoneNoiseCancelling" not in camData:
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = camData["microphoneNoiseCancelling"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoNotificationsSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "Notifications",
            entry,
            hass,
            config_entry,
            "mdi:bell",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setNotificationsEnabled,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setNotificationsEnabled,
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
            self._attr_is_on = camData["notifications"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoAutoUpgradeSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "Automatically Upgrade Firmware",
            entry,
            hass,
            config_entry,
            "mdi:cloud-download",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setFirmwareAutoUpgradeConfig,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setFirmwareAutoUpgradeConfig,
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
            self._attr_is_on = camData["autoUpgradeEnabled"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoAutomaticRebootSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "Automatic Reboot",
            entry,
            hass,
            config_entry,
            "mdi:restart-alert",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setReboot,
            True,
            None,
            None,
            30,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setReboot,
            False,
            None,
            None,
            30,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if (
            not camData
            or "rebootEnabled" not in camData
            or camData["rebootEnabled"] is None
        ):
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = camData["rebootEnabled"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoRichNotificationsSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "Rich Notifications",
            entry,
            hass,
            config_entry,
            "mdi:bell",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setNotificationsEnabled,
            None,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setNotificationsEnabled,
            None,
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
            self._attr_is_on = camData["rich_notifications"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoAlarmEventTypeSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry, eventType: str):
        self.eventType = eventType
        TapoSwitchEntity.__init__(
            self,
            f"Trigger alarm on {eventType}",
            entry,
            hass,
            config_entry,
            "mdi:exclamation",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setAlertEventType,
            self.eventType,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setAlertEventType,
            self.eventType,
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
            if "alert_event_types" in camData and camData["alert_event_types"]:
                for alertEventType in camData["alert_event_types"]:
                    if alertEventType["name"] == self.eventType:
                        self._attr_is_on = alertEventType["enabled"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoLensDistortionCorrectionSwitch(TapoSwitchEntity):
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
            f"Lens Distortion Correction{" - " + specific_name if specific_name else ""}",
            entry,
            hass,
            config_entry,
            "mdi:google-lens",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setLensDistortionCorrection,
            True,
            [self.chn_id] if self.chn_id else None,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setLensDistortionCorrection,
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
            ldc_value = camData["lens_distrotion_correction"]
            if isinstance(ldc_value, dict):
                ldc_value = ldc_value.get(self.read_chn_id)
            self._attr_is_on = ldc_value == "on"
            self._attr_state = "on" if self._attr_is_on else "off"
