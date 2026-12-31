"""Tapo switch entities, part 1."""

import datetime

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .const import ENABLE_MEDIA_SYNC, MEDIA_SYNC_HOURS
from .tapo.entities import TapoSwitchEntity
from .utils import async_update_sync_sensors, getColdDirPathForEntry


class TapoEnableMediaSyncSwitch(TapoSwitchEntity):
    def __init__(
        self,
        entry: dict,
        hass: HomeAssistant,
        config_entry,
        entry_storage: Store,
        savedValue: bool,
    ):
        self._attr_extra_state_attributes = {}
        TapoSwitchEntity.__init__(
            self,
            "Media Sync",
            entry,
            hass,
            config_entry,
            "mdi:sync",
        )
        self._entry_storage = entry_storage
        self._attr_state = "on" if savedValue else "off"
        entry[ENABLE_MEDIA_SYNC] = savedValue

    async def async_turn_on(self) -> None:
        await self._entry_storage.async_save({ENABLE_MEDIA_SYNC: True})
        self._entry[ENABLE_MEDIA_SYNC] = True
        self._attr_state = "on"
        ts = datetime.datetime.utcnow().timestamp()
        self._entry["lastMediaSyncActivity"] = ts
        self._entry["lastMediaSyncStart"] = 0
        self._entry["downloadProgress"] = "Starting"
        await async_update_sync_sensors(
            self._hass, self._config_entry.entry_id, self._entry
        )
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        await self._entry_storage.async_save({ENABLE_MEDIA_SYNC: False})
        self._entry[ENABLE_MEDIA_SYNC] = False
        self._attr_state = "off"
        self._entry["downloadProgress"] = "Disabled"
        self._entry["lastMediaSyncActivity"] = datetime.datetime.utcnow().timestamp()
        await async_update_sync_sensors(
            self._hass, self._config_entry.entry_id, self._entry
        )
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        mediaSyncHours = self._config_entry.data.get(MEDIA_SYNC_HOURS)
        self._attr_extra_state_attributes["sync_hours"] = mediaSyncHours
        self._attr_extra_state_attributes["storage_path"] = getColdDirPathForEntry(
            self._hass, self._config_entry.entry_id
        )


class TapoChimeRingtoneSwitch(TapoSwitchEntity):
    def __init__(
        self,
        entry: dict,
        hass: HomeAssistant,
        config_entry,
        macAddress: str,
    ):
        self.macAddress = macAddress
        TapoSwitchEntity.__init__(
            self,
            f"{macAddress} - Chime Ringtone",
            entry,
            hass,
            config_entry,
            "mdi:bell-ring",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setChimeAlarmConfigure, self.macAddress, True
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setChimeAlarmConfigure, self.macAddress, False
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if (
            not camData
            or "chimeAlarmConfigurations" not in camData
            or len(camData["chimeAlarmConfigurations"]) == 0
            or self.macAddress not in camData["chimeAlarmConfigurations"]
        ):
            self._attr_state = STATE_UNAVAILABLE
        else:
            chimeData = camData["chimeAlarmConfigurations"][self.macAddress]
            if "on_off" not in chimeData:
                self._attr_is_on = False
            else:
                self._attr_is_on = chimeData["on_off"] == 1
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoDualLinkageTargetSwitch(TapoSwitchEntity):
    def __init__(
        self, entry: dict, hass: HomeAssistant, config_entry, target_type: str
    ):
        self.target_type = target_type
        target_label = target_type[:1].upper() + target_type[1:]
        TapoSwitchEntity.__init__(
            self,
            f"Smart Dual Track - {target_label}",
            entry,
            hass,
            config_entry,
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setLinkageTargetSetting,
            f"{self.target_type}_enabled",
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setLinkageTargetSetting,
            f"{self.target_type}_enabled",
            False,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if (
            not camData
            or "dualLinkageTargetSetting" not in camData
            or f"{self.target_type}_enabled" not in camData["dualLinkageTargetSetting"]
        ):
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = (
                camData["dualLinkageTargetSetting"][f"{self.target_type}_enabled"]
                == "on"
            )
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoHDRSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "HDR",
            entry,
            hass,
            config_entry,
            "mdi:hdr",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setHDR,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setHDR,
            False,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if (
            not camData
            or "videoQualities" not in camData
            or "video" not in camData["videoQualities"]
            or "main" not in camData["videoQualities"]["video"]
            or "hdr" not in camData["videoQualities"]["video"]["main"]
        ):
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = camData["videoQualities"]["video"]["main"]["hdr"] == "1"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoRecordingPlanSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "Record to SD Card",
            entry,
            hass,
            config_entry,
            "mdi:record-rec",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setRecordPlan,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setRecordPlan,
            False,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if not camData or "enabled" not in camData["recordPlan"]:
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = camData["recordPlan"]["enabled"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"


class TapoMicrophoneMuteSwitch(TapoSwitchEntity):
    def __init__(self, entry: dict, hass: HomeAssistant, config_entry):
        TapoSwitchEntity.__init__(
            self,
            "Microphone - Mute",
            entry,
            hass,
            config_entry,
            "mdi:microphone-off",
        )

    async def async_update(self) -> None:
        await self._coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setMicrophone,
            None,
            True,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "on"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        result = await self._hass.async_add_executor_job(
            self._controller.setMicrophone,
            None,
            False,
        )
        if "error_code" not in result or result["error_code"] == 0:
            self._attr_state = "off"
        self.async_write_ha_state()
        await self._coordinator.async_request_refresh()

    def updateTapo(self, camData):
        if not camData or "microphoneMute" not in camData:
            self._attr_state = STATE_UNAVAILABLE
        else:
            self._attr_is_on = camData["microphoneMute"] == "on"
            self._attr_state = "on" if self._attr_is_on else "off"
