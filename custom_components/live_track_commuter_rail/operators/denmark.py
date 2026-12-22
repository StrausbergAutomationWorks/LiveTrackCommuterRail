"""Denmark's commuter railroads, DSB S-tog (Copenhagen) and Lokaltog (Zealand, Lolland and Falster): one config entry
each. No Home Assistant imports. SSOT 28.

Decided 2026-12-21: both here (Denmark's other railroads are Live Track Intercity Rail's); each user's own free
Dataudveksleren account; every train from the timetable along its line, corrected by its live times, always an estimate
(danish_runs.py). Measured: Live Track Intercity Rail's DK_SIRI_ET_DATAUDVEKSLEREN_20261218.md.

THE LOOK. S-tog's line colours are OpenStreetMap's, Lokaltog's the timetable's own (decided 15:17); a line neither knows is
grey. A label is black or white, whichever has the better WCAG contrast with the line's colour (15:23), computed, so a
colour added later follows. As Perth's: the line's colour filled with a white ring; swapped, a white disc with the ring in
the line's colour. All seven S-tog colours take black, so the label stays black on the white disc.

DIRECTION (decided; 06_MAP_CONTRACT.md D4a-direction asks for a decision where no line ends at a hub). A, B, Bx, C, E and
H run THROUGH København H: the swapped look toward it, the filled one once they have left it. MEASURED: on 2 February
2027 every one of their 711 trains calls there. F never does, and Lokaltog has no hub: one look both ways.

LABEL the line (A, Bx, 910), Lokaltog's without its R (930R reads 930): LOOKED AT, "930R" runs over the disc's ring,
no two lines share a number, the colour marks the R lines and the hover keeps it. A DISC for both, as every commuter train here: the pill is
Intercity Rail's (decided 2026-12-22; 0.1.10 drew Lokaltog in one).
HOVER the line, the train number and the ends: "S-tog A 614557 · Hillerød–Hundige".
LATE from 3 minutes, no second tier: DSB counts an S-tog on time within three minutes, and Movia's contract with Lokaltog
the same. DELAY only where the railroad said a time for the next stop: a train with no live times has none.
"""

from __future__ import annotations

import datetime as dt
from typing import Any, Mapping, Sequence

from saw_livetrack.dataudveksleren import PORTAL_URL
from saw_livetrack.rejseplan import ATTRIBUTION, FEEDS, GTFS_URL, TERMS_URL

from .base import SOURCE_REJSEPLAN, Obs, Operator
from .perth import look

BLACK = "#000000"
WHITE = "#FFFFFF"
GREY = "#808080"
S_TOG, LOKALTOG = "s_tog", "lokaltog"
R_NET, LOCAL = "#0065AA", "#FDAE00"
COLOURS: dict[str, dict[str, str]] = {
    S_TOG: {"A": "#00A4EB", "B": "#50AE30", "Bx": "#ADCE6D", "C": "#F68B1F", "E": "#7670B3", "F": "#FCC019", "H": "#E63511"},
    LOKALTOG: {**dict.fromkeys(("110R", "210R", "510R", "710R", "920R", "930R", "940R", "950R", "960R"), R_NET),
               **dict.fromkeys(("410", "910"), LOCAL)},
}
HUB = "København H"
LATE_MIN = 3
HOVER_NAMES = {S_TOG: "S-tog", LOKALTOG: "Lokaltog"}
# A train is drawn on its own trip's shape, or at a call where a stretch cannot be placed on it; no stop is over 90 m from
# its line (MEASURED). Perth's scale.
OFF_RAIL_M = 1000.0


def luminance(colour: str) -> float:
    """WCAG 2 relative luminance of "#RRGGBB"."""
    def channel(v: int) -> float:
        c = v / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(int(colour[i:i + 2], 16)) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def black_text(fill: str) -> bool:
    """Whether black contrasts more with the fill than white does."""
    lum = luminance(fill)
    return (lum + 0.05) / 0.05 >= 1.05 / (lum + 0.05)


def show(name: str) -> str:
    """A station as a rider says it: "Vanløse (S-tog)" -> "Vanløse"."""
    n = (name or "").strip()
    return n[: -len(" (S-tog)")] if n.endswith(" (S-tog)") else n


def toward_hub(calls: Sequence[str], at: int, state: str) -> bool:
    """Whether a train at call `at` ("standing" there or "running" from it) of a trip calling at `calls` is on its way to
    København H: until it leaves it. One that starts there is leaving from the first."""
    if HUB not in calls:
        return False
    h = len(calls) - 1 - list(calls)[::-1].index(HUB)
    if h == 0:
        return False
    return at < h or (at == h and (state == "standing" or h == len(calls) - 1))


def hover(feed: str, line: str, train: str, calls: Sequence[str]) -> str:
    head = " ".join(x for x in (HOVER_NAMES[feed], line, train) if x)
    ends = "–".join(show(n) for n in (calls[0], calls[-1]) if n) if calls else ""
    return f"{head} · {ends}" if ends else head


def parse(rows: list[Mapping[str, Any]]) -> list[Obs]:
    """danish_runs' rows -> observations, every one in service, at the position it is drawn."""
    return [Obs(vehicle_id=r["key"], lat=r["lat"], lon=r["lon"],
                observed_at=dt.datetime.fromtimestamp(r["at"], dt.timezone.utc), in_service=True,
                train=r["train"] or None, line=None, reported_course=None, trip_id=r["key"]) for r in rows or ()]


def label(feed: str, line: str) -> str:
    """The line as the disc shows it: Lokaltog's without its R (LABEL)."""
    return line.removesuffix("R") if feed == LOKALTOG else line


def _stops(feed: str):
    colours = COLOURS[feed]

    def stops(rows: list[Mapping[str, Any]], static: dict[str, Any] | None, now: float
              ) -> tuple[dict[str, tuple[str, float | None]], dict[str, int], dict[str, dict[str, Any]]]:
        """(next_stops {trip: (name, eta)}, trip_delays {trip: seconds}, extras {vehicle: keys})."""
        nxt: dict[str, tuple[str, float | None]] = {}
        delays: dict[str, int] = {}
        extras: dict[str, dict[str, Any]] = {}
        for r in rows or ():
            key, line = r["key"], r["code"]
            if r["next"] is not None:
                nxt[key] = (show(r["next"][0]), r["next"][1])
            if r["delay_s"] is not None:
                delays[key] = r["delay_s"]
            fill = colours.get(line, GREY)
            extras[key] = {"line_name": hover(feed, line, r["train"], r["calls"]), "late_threshold_min": LATE_MIN,
                           "marker_label": label(feed, line) or r["train"],
                           **look(fill, toward_hub(r["calls"], r["call"], r["state"]), black_text(fill))}
        return nxt, delays, extras
    return stops


def _operator(op_id: str, name: str, feed: str) -> Operator:
    return Operator(
        # ! Permanent once released (operators/__init__.py). Decided 2026-12-21.
        id=op_id,
        name=name,
        short=name,
        regions=("DK",),
        # Nothing is asked for at a poll: the timetable is the shared client's copy, the live times are pushed.
        positions_url=GTFS_URL,
        parse=parse,
        parse_stops=_stops(feed),
        source=SOURCE_REJSEPLAN,
        rejseplan_feed=feed,
        dataset=FEEDS[feed][3],
        off_rail_m=OFF_RAIL_M,
        narn=False,
        attribution=ATTRIBUTION,
        terms_url=TERMS_URL,
        key_url=PORTAL_URL,
    )


DENMARK: tuple[Operator, ...] = (_operator("s_tog", "DSB S-tog", S_TOG), _operator("lokaltog", "Lokaltog", LOKALTOG))
