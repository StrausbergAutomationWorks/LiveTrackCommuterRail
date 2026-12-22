"""Live Track Commuter Rail for Home Assistant.

Live positions of commuter trains on the shared Live Track map, one config
entry per commuter railroad, each read from that railroad's own
GTFS-Realtime feed. Original work, not affiliated with any operator.
"""

from __future__ import annotations

from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, Platform
from homeassistant.core import HomeAssistant

from .const import CONF_OPERATOR, DOMAIN
from .coordinator import CommuterRailCoordinator
from .operators import OPERATORS
from .shared_map_card import async_offer_map_card, async_withdraw_map_card

HERE = Path(__file__).parent

# ! A new platform needs a FULL Home Assistant restart, not a reload: a reload
# re-runs setup against the modules already imported (06_MAP_CONTRACT.md D6a-0c).
PLATFORMS: list[Platform] = [Platform.GEO_LOCATION, Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up one operator."""
    op = OPERATORS[entry.data[CONF_OPERATOR]]
    # LiveTrackMapCard, shipped in frontend/: served once per run, offered, and
    # the one dashboard resource row reconciled (backlog 291). Never raises.
    await async_offer_map_card(hass, DOMAIN, HERE / "frontend")
    coordinator = CommuterRailCoordinator(hass, entry, op)
    try:
        await coordinator.async_config_entry_first_refresh()
    except BaseException:
        # A failed setup is retried with a NEW coordinator: give back this one's
        # claim on the shared Digitraffic client, or it would never be released.
        coordinator.release()
        raise
    entry.async_on_unload(coordinator.release)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator

    async def _save_live(_event) -> None:
        await coordinator.async_save_live()

    if coordinator.live_feed_status is not None:
        # Home Assistant's shutdown does not unload entries: Denmark's live times are written down here (SSOT 28).
        entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _save_live))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload one railroad. The map card is NOT withdrawn here: every restart
    and reload unloads, and that is not an uninstall (card SSOT 67.6);
    async_remove_entry does it."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        coordinator = hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
        if coordinator is not None:
            await coordinator.async_save_live()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """A railroad was deleted. The domain's LAST one withdraws the map card:
    every railroad is its own entry."""
    if not [e for e in hass.config_entries.async_entries(DOMAIN)
            if e.entry_id != entry.entry_id]:
        await async_withdraw_map_card(hass, DOMAIN)


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload when options change, so a new interval or filter takes effect."""
    await hass.config_entries.async_reload(entry.entry_id)
