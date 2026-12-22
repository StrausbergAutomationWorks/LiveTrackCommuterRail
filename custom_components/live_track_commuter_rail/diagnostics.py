"""Diagnostics download. The key, and all four values of a Dataudveksleren account, are redacted; nothing else here is
secret."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import ACCOUNT_KEYS, CONF_API_KEY, DOMAIN

TO_REDACT = {CONF_API_KEY, *ACCOUNT_KEYS}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    data = coordinator.data or {}
    return {
        "entry": {"data": async_redact_data(dict(entry.data), TO_REDACT),
                  "options": async_redact_data(dict(entry.options), TO_REDACT)},
        "operator": coordinator.operator.id,
        "feed_timestamp": coordinator.feed_timestamp,
        "counts": {k: data.get(k) for k in
                   ("trains_in_service", "non_revenue", "vehicles_in_feed", "off_rail", "stale",
                    "track_paths", "estimated")},
        "track_lines": coordinator.track_lines,
        "tunnel_ways": coordinator.tunnel_ways,
        "published": len(data.get("vehicles") or {}),
        "fleet": coordinator.fleet.stats(),
        "timetable": coordinator.timetable,
        "rail_segments": coordinator.rail_segments,
        "rail_shape_segments": coordinator.rail_shape_segments,
        "trip_coverage": coordinator.trip_coverage,
        "renfe_client": coordinator.renfe_stats,
        "adelaide_metro_client": coordinator.adelaide_metro_stats,
        "transperth_client": coordinator.transperth_stats,
        "denmark": coordinator.rejseplan_stats,
        "live_feed": coordinator.live_feed_status,
        "trafikverket_client": coordinator.trafikverket_stats,
        "tfnsw_client": coordinator.tfnsw_stats,
        "transport_vic_client": coordinator.vic_stats,
        "irish_rail": coordinator.irish_rail_stats,
        "plausible": coordinator.plausible_stats,
    }
