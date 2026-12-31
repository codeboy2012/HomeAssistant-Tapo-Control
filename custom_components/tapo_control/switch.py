import datetime
from homeassistant.core import HomeAssistant
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.helpers.storage import Store

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, LOGGER, ENABLE_MEDIA_SYNC, MEDIA_SYNC_HOURS
from .tapo.entities import TapoSwitchEntity
from .utils import (
    async_update_sync_sensors,
    async_force_entry_refresh,
    check_and_create,
    check_functionality,
    getColdDirPathForEntry,
    getEntryStorageFile,
)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    LOGGER.debug("Setting up switches")
    entry: dict = hass.data[DOMAIN][config_entry.entry_id]

    switches = []

    async def setupEntities(entry):
        childID = ""
        if entry["isChild"]:
            childID = entry["camData"]["basic_info"]["dev_id"]
        entry_storage = Store(
            hass, version=1, key=getEntryStorageFile(config_entry, childID)
        )
        entry_stored_data = await entry_storage.async_load()
        switches = []
        tapoPrivacySwitch = await check_and_create(
            entry, hass, TapoPrivacySwitch, "getPrivacyMode", config_entry
        )
        if tapoPrivacySwitch:
            LOGGER.debug("Adding tapoPrivacySwitch...")
            switches.append(tapoPrivacySwitch)

        if entry_stored_data is None or ENABLE_MEDIA_SYNC not in entry_stored_data:
            await entry_storage.async_save({ENABLE_MEDIA_SYNC: False})
            entry_stored_data = await entry_storage.async_load()

        if (
            "alert_event_types" in entry["camData"]
            and entry["camData"]["alert_event_types"]
        ):
            for alertEventType in entry["camData"]["alert_event_types"]:
                switches.append(
                    TapoAlarmEventTypeSwitch(
                        entry, hass, config_entry, alertEventType["name"]
                    )
                )

        if entry["controller"].isKLAP is False:
            tapoEnableMediaSyncSwitch = TapoEnableMediaSyncSwitch(
                entry,
                hass,
                config_entry,
                entry_storage,
                entry_stored_data[ENABLE_MEDIA_SYNC],
            )
            if tapoEnableMediaSyncSwitch:
                LOGGER.debug("Adding TapoEnableMediaSyncSwitch...")
                switches.append(tapoEnableMediaSyncSwitch)

        tapoLensDistortionCorrectionSwitchAvailable = await check_functionality(
            entry,
            hass,
            TapoLensDistortionCorrectionSwitch,
            "getLensDistortionCorrection",
        )
        if tapoLensDistortionCorrectionSwitchAvailable:
            if entry["chInfo"]:
                for lens in entry["chInfo"]:
                    chn_alias = lens.get("chn_alias", "")
                    chn_id = lens.get("chn_id")
                    ldc_value = entry["camData"].get("lens_distrotion_correction")
                    if isinstance(ldc_value, dict) and (
                        str(chn_id) not in ldc_value
                        or ldc_value.get(str(chn_id)) is None
                    ):
                        continue
                    LOGGER.debug(
                        f"Adding tapoLensDistortionCorrectionSwitch for {chn_alias}, id: {chn_id}..."
                    )
                    switches.append(
                        TapoLensDistortionCorrectionSwitch(
                            entry, hass, config_entry, chn_alias, chn_id
                        )
                    )
            else:
                LOGGER.debug("Adding tapoLensDistortionCorrectionSwitch...")
                switches.append(
                    TapoLensDistortionCorrectionSwitch(entry, hass, config_entry)
                )

        if "led" in entry["camData"] and entry["camData"]["led"] is not None:
            tapoIndicatorLedSwitch = TapoIndicatorLedSwitch(entry, hass, config_entry)
            LOGGER.debug("Adding tapoIndicatorLedSwitch...")
            switches.append(tapoIndicatorLedSwitch)

        if (
            "record_audio" in entry["camData"]
            and entry["camData"]["record_audio"] is not None
        ):
            tapoRecordAudioSwitch = TapoRecordAudioSwitch(entry, hass, config_entry)
            LOGGER.debug("Adding tapoRecordAudioSwitch...")
            switches.append(tapoRecordAudioSwitch)

        if (
            "diagnose_mode" in entry["camData"]
            and entry["camData"]["diagnose_mode"] is not None
            and "diagnose_mode" in entry["camData"]["diagnose_mode"]
            and entry["camData"]["diagnose_mode"]["diagnose_mode"] is not None
        ):
            tapoDiagnoseModeSwitch = TapoDiagnoseModeSwitch(entry, hass, config_entry)
            LOGGER.debug("Adding tapoDiagnoseModeSwitch...")
            switches.append(tapoDiagnoseModeSwitch)

        if (
            "smart_track_config" in entry["camData"]
            and entry["camData"]["smart_track_config"] is not None
            and isinstance(entry["camData"]["smart_track_config"], dict)
        ):
            for smartTrackType in entry["camData"]["smart_track_config"]:
                tapoSmartTrackType = TapoSmartTrackSwitch(
                    entry, hass, config_entry, smartTrackType
                )
                LOGGER.debug("Adding tapoCoverSwitch " + smartTrackType + "...")
                switches.append(tapoSmartTrackType)

        if (
            "cover_config" in entry["camData"]
            and entry["camData"]["cover_config"] is not None
            and "enabled" in entry["camData"]["cover_config"]
            and entry["camData"]["cover_config"]["enabled"] is not None
        ):
            tapoCoverSwitch = TapoCoverSwitch(entry, hass, config_entry)
            LOGGER.debug("Adding tapoCoverSwitch...")
            switches.append(tapoCoverSwitch)

        tapoFlipSwitchAvailable = await check_functionality(
            entry, hass, TapoFlipSwitch, "getImageFlipVertical"
        )
        if tapoFlipSwitchAvailable:
            if entry["chInfo"]:
                for lens in entry["chInfo"]:
                    chn_alias = lens.get("chn_alias", "")
                    chn_id = lens.get("chn_id")
                    flip_value = entry["camData"].get("flip")
                    if isinstance(flip_value, dict) and (
                        str(chn_id) not in flip_value
                        or flip_value.get(str(chn_id)) is None
                    ):
                        continue
                    LOGGER.debug(
                        f"Adding tapoFlipSwitch for {chn_alias}, id: {chn_id}..."
                    )
                    switches.append(
                        TapoFlipSwitch(entry, hass, config_entry, chn_alias, chn_id)
                    )
            else:
                LOGGER.debug("Adding tapoFlipSwitch...")
                switches.append(TapoFlipSwitch(entry, hass, config_entry))

        tapoAutoTrackSwitch = await check_and_create(
            entry, hass, TapoAutoTrackSwitch, "getAutoTrackTarget", config_entry
        )
        if tapoAutoTrackSwitch:
            LOGGER.debug("Adding tapoAutoTrackSwitch...")
            switches.append(tapoAutoTrackSwitch)

        tapoPatrolModeSwitch = await check_and_create(
            entry, hass, TapoPatrolModeSwitch, "getCruise", config_entry
        )
        if tapoPatrolModeSwitch:
            LOGGER.debug("Adding tapoPatrolModeSwitch...")
            switches.append(tapoPatrolModeSwitch)

        tapoNotificationsSwitch = await check_and_create(
            entry,
            hass,
            TapoNotificationsSwitch,
            "getNotificationsEnabled",
            config_entry,
        )
        if tapoNotificationsSwitch:
            LOGGER.debug("Adding tapoNotificationsSwitch...")
            switches.append(tapoNotificationsSwitch)

        tapoRichNotificationsSwitch = await check_and_create(
            entry,
            hass,
            TapoRichNotificationsSwitch,
            "getNotificationsEnabled",
            config_entry,
        )
        if tapoRichNotificationsSwitch:
            LOGGER.debug("Adding tapoRichNotificationsSwitch...")
            switches.append(tapoRichNotificationsSwitch)

        tapoAutoUpgradeSwitch = await check_and_create(
            entry,
            hass,
            TapoAutoUpgradeSwitch,
            "getFirmwareAutoUpgradeConfig",
            config_entry,
        )
        if tapoAutoUpgradeSwitch:
            LOGGER.debug("Adding tapoAutoUpgradeSwitch...")
            switches.append(tapoAutoUpgradeSwitch)

        if (
            "rebootEnabled" in entry["camData"]
            and entry["camData"]["rebootEnabled"] is not None
        ):
            tapoAutomaticRebootSwitch = await check_and_create(
                entry,
                hass,
                TapoAutomaticRebootSwitch,
                "getReboot",
                config_entry,
            )
            if tapoAutomaticRebootSwitch:
                LOGGER.debug("Adding tapoAutomaticRebootSwitch...")
                switches.append(tapoAutomaticRebootSwitch)

        tapoRecordingPlanSwitch = await check_and_create(
            entry,
            hass,
            TapoRecordingPlanSwitch,
            "getRecordPlan",
            config_entry,
        )
        if tapoRecordingPlanSwitch:
            LOGGER.debug("Adding tapoRecordingPlanSwitch...")
            switches.append(tapoRecordingPlanSwitch)

        if _rawBlock(entry["camData"], "getCircularRecordingConfig") is not None:
            LOGGER.debug("Adding tapoCircularRecordingSwitch...")
            switches.append(TapoCircularRecordingSwitch(entry, hass, config_entry))

        if _rawBlock(entry["camData"], "getMediaEncrypt") is not None:
            LOGGER.debug("Adding tapoMediaEncryptionSwitch...")
            switches.append(TapoMediaEncryptionSwitch(entry, hass, config_entry))

        if (
            _rawBlock(entry["camData"], "getLinecrossingDetectionConfig")
            is not None
        ):
            LOGGER.debug("Adding tapoLineCrossingDetectionSwitch...")
            switches.append(
                TapoLineCrossingDetectionSwitch(entry, hass, config_entry)
            )

        if (
            "microphoneMute" in entry["camData"]
            and entry["camData"]["microphoneMute"] is not None
        ):
            tapoMicrophoneMuteSwitch = await check_and_create(
                entry,
                hass,
                TapoMicrophoneMuteSwitch,
                "getAudioConfig",
                config_entry,
            )
            if tapoMicrophoneMuteSwitch:
                LOGGER.debug("Adding tapoMicrophoneMuteSwitch...")
                switches.append(tapoMicrophoneMuteSwitch)

        if (
            "microphoneNoiseCancelling" in entry["camData"]
            and entry["camData"]["microphoneNoiseCancelling"] is not None
        ):
            tapoMicrophoneNoiseCancellationSwitch = await check_and_create(
                entry,
                hass,
                TapoMicrophoneNoiseCancellationSwitch,
                "getAudioConfig",
                config_entry,
            )
            if tapoMicrophoneNoiseCancellationSwitch:
                LOGGER.debug("Adding tapoMicrophoneNoiseCancellationSwitch...")
                switches.append(tapoMicrophoneNoiseCancellationSwitch)
        if (
            "chimeAlarmConfigurations" in entry["camData"]
            and entry["camData"]["chimeAlarmConfigurations"] is not None
            and len(entry["camData"]["chimeAlarmConfigurations"]) > 0
        ):
            for macAddress in entry["camData"]["chimeAlarmConfigurations"]:
                tapoChimeRingtoneSwitch = TapoChimeRingtoneSwitch(
                    entry, hass, config_entry, macAddress
                )
                switches.append(tapoChimeRingtoneSwitch)
        if (
            "videoCapability" in entry["camData"]
            and entry["camData"]["videoCapability"] is not None
            and entry["camData"]["videoCapability"] is not False
            and "video_capability" in entry["camData"]["videoCapability"]
            and "main" in entry["camData"]["videoCapability"]["video_capability"]
            and "hdrs"
            in entry["camData"]["videoCapability"]["video_capability"]["main"]
            and "videoQualities" in entry["camData"]
            and "video" in entry["camData"]["videoQualities"]
            and "main" in entry["camData"]["videoQualities"]["video"]
            and "hdr" in entry["camData"]["videoQualities"]["video"]["main"]
        ):
            tapoHDRSwitch = await check_and_create(
                entry,
                hass,
                TapoHDRSwitch,
                "getVideoQualities",
                config_entry,
            )
            if tapoHDRSwitch:
                LOGGER.debug("Adding tapoHDRSwitch...")
                switches.append(tapoHDRSwitch)

        if (
            "dualLinkageCapability" in entry["camData"]
            and entry["camData"]["dualLinkageCapability"] is not None
        ):
            for key in entry["camData"]["dualLinkageCapability"]:
                if "_support" in key:
                    support_type = key.removesuffix("_support")
                    if str(entry["camData"]["dualLinkageCapability"][key]) == "1":
                        switches.append(
                            TapoDualLinkageTargetSwitch(
                                entry, hass, config_entry, support_type
                            )
                        )
                    else:
                        LOGGER.debug(
                            f"Skipping adding switch for {support_type}, value is {entry["camData"]["dualLinkageCapability"][key]}."
                        )
                else:
                    LOGGER.warning(
                        f"Unexpected key {key} for dualLinkageCapability: {entry["camData"]["dualLinkageCapability"]}"
                    )

        return switches

    switches = await setupEntities(entry)

    for childDevice in entry["childDevices"]:
        switches.extend(await setupEntities(childDevice))

    if switches:
        LOGGER.debug("Adding switch entities...")
        async_add_entities(switches)
    else:
        LOGGER.debug("No switch entities available.")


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


from .switch_core_1 import *  # noqa: E402,F401,F403
from .switch_core_2 import *  # noqa: E402,F401,F403
from .switch_core_3 import *  # noqa: E402,F401,F403
from .switch_core_4 import *  # noqa: E402,F401,F403
from .switch_extra import *  # noqa: E402,F401,F403
