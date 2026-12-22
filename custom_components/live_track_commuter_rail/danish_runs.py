"""Denmark's commuter trains (DSB S-tog, Lokaltog) drawn from their timetable, each placed along its trip's own shape,
corrected by its live times and published as the map contract's NO-FIX estimate (06_MAP_CONTRACT.md D3d). No Home
Assistant imports. SSOT 28.

Decided 2026-12-21: "Every Danish train will be placed from the timetable along its route and corrected by the live
times." Denmark publishes no positions. The timetable (Rejseplanen's, cut to its trains, one copy per Home Assistant),
the live times (SIRI-ET, the user's own Dataudveksleren subscription), the join of the two and which runs are out now are
saw-livetrack's (rejseplan.load_table, LiveFeed, runs_now). Where a run is drawn and what is published are
irish_runs.py's, as Perth's are (perth_runs.py). This module is what differs:

THE TIMETABLE (Timetable). An SQLite cache, not a zip, so StaticTimetable is not used. It is read again when the shared
client has a newer one and at each Danish midnight (load_table holds four dates, from yesterday). MEASURED on the
timetable of 2026-12-14: 0.15 s for S-tog, 0.08 s for Lokaltog; 37 and 77 shapes on 2 February 2027. The shapes run in
the direction of travel, so none is stored reversed.

THE RUNS (DanishRuns). The library's Run has the names IrishRuns reads but three: `code` is the line, `trip_id` the run
id, `delay` None (a delay is known only call by call).

NEVER BACK ALONG THE LINE. A live time that says "later" puts a train between two stops behind where it was drawn. It is
held there until it has caught up, unless it is HELD_BACK_M or more behind: then the live times have really moved it.
Live Track Intercity Rail's rule for the same trains, with one exception: a train heard of for the first time is put where
its live times say, since what was drawn before was the timetable's guess (after a restart, every train).
"""

from __future__ import annotations

import logging
import sqlite3
from types import SimpleNamespace
from typing import Any, Callable, Mapping

from saw_livetrack import rejseplan as rp
from saw_livetrack.gtfs import STATIC_VERSION

from .irish_runs import COURSE_SPAN_M, IrishRuns, bearing, point_at

_LOGGER = logging.getLogger(__name__)

# Less than this behind where a train was last drawn: held (module docstring).
HELD_BACK_M = 5000.0


def distill(table: Mapping[str, Any], version: str) -> dict[str, Any]:
    """rejseplan.load_table's table -> the timetable everything here reads: `rail_shapes` (rail.RailCheck and the lines
    drawn on), `trip_shapes` (run id -> [shape, reversed]), `stop_pos` and `stops` as a GTFS timetable has them (Fleet),
    and the runs with their stations' names as `table`."""
    shapes = table["shapes"]
    order = sorted(shapes)
    at = {sid: i for i, sid in enumerate(order)}
    names = {s: rp.station_name(n) for s, n in table["names"].items()}
    return {
        "v": STATIC_VERSION, "fetched_at": version, "feed_version": table.get("source_version"),
        "rail_shapes": [shapes[sid] for sid in order],
        # One trip, one shape: neither railroad has a train split in two trips (MEASURED, both timetables checked).
        "trip_shapes": {rid: [at[run["shapes"][0]], False] for rid, run in table["runs"].items()
                        if len(run["shapes"]) == 1 and run["shapes"][0] in at},
        "stops": names, "stop_pos": table["stops"],
        "table": {**{k: v for k, v in table.items() if k != "shapes"}, "stop_names": names},
    }


class Timetable:
    """One railroad's trains from the shared client's cache (module docstring, THE TIMETABLE)."""

    def __init__(self, client: Any, feed: str) -> None:
        self._client, self.feed = client, feed
        self._version: str | None = None
        self.data: dict[str, Any] | None = None

    def refresh(self, now: float) -> dict[str, Any] | None:
        """The timetable for `now`, or None before there is one. Asking for the cache's path starts the client's daily
        check when one is due. Blocking: the executor. A cache that cannot be read leaves the last timetable in place."""
        path = self._client.path()
        version = "%s|%s" % (self._client.version(), rp.local_day(now))
        if path is not None and version != self._version:
            try:
                self.data = distill(rp.load_table(path, self.feed, rp.local_day(now)), version)
                self._version = version
            except (OSError, ValueError, KeyError, sqlite3.Error) as err:
                _LOGGER.debug("%s: the timetable was not read: %s", self.feed, type(err).__name__)
        return self.data

    @property
    def info(self) -> dict[str, Any] | None:
        """For diagnostics."""
        d = self.data
        if d is None:
            return None
        return {"feed_version": d["feed_version"], "read_for": d["fetched_at"], "runs": len(d["table"]["runs"]),
                "shapes": len(d["rail_shapes"])}


def call_index(run: Any) -> int:
    """Which of the TIMETABLE's calls run.index is: a cancelled call is not in run.times, and a train still runs to or
    from København H when it does not stop there today."""
    call = run.times[run.index][0]
    calls = run.run["calls"]
    same = [k for k, c in enumerate(calls) if c[0] == call["stop"]]
    if len(same) > 1:
        # A stop called at twice: the call whose place among the ones served fits.
        nth = sum(1 for t in run.times[:run.index] if t[0]["stop"] == call["stop"])
        return same[min(nth, len(same) - 1)]
    return same[0] if same else min(run.index, len(calls) - 1)


class DanishRuns(IrishRuns):
    """Per config entry: the runs out now, the calls placed on each trip's shape, how far along it each train was last
    drawn, and the position published last. poll() in the executor, publish() on the event loop after Fleet; never both
    at once."""

    def __init__(self, live: rp.LiveFeed | None = None) -> None:
        super().__init__()
        self.live = live
        self._index: rp.Index | None = None
        self._along: dict[str, tuple[Any, float, bool]] = {}
        # Trains held where they were last drawn this poll (NEVER BACK ALONG THE LINE).
        self.waiting = 0

    def poll(self, static: Mapping[str, Any] | None, now: float) -> list[dict[str, Any]]:  # type: ignore[override]
        """One row per train out now, each with where it is drawn (IrishRuns._row), its train number (`train`), the
        timetable's stations (`calls`) and which of them it is at or from (`call`). Blocking: the executor."""
        self._fresh(static)
        # Taken before anything else: the inbox is emptied, and the file read, whether or not there is a timetable yet.
        times = self.live.take(now) if self.live is not None else rp.LiveTimes()
        table = (static or {}).get("table") or {}
        if not table.get("runs"):
            self.rows, self.skipped, self.unplaced, self.waiting = {}, {"no_timetable": 1}, 0, 0
            return []
        if self._index is None or self._index.table is not table:
            self._index = rp.Index(table)
        runs, skipped = rp.runs_now(self._index, times, now)
        pos_of, names = table["stops"], table["stop_names"]
        rows: list[dict[str, Any]] = []
        unplaced = self.waiting = 0
        for run in runs:
            view = SimpleNamespace(key=run.key, code=run.run["product"], trip_id=run.rid, delay=None, times=run.times,
                                   index=run.index, state=run.state)
            row = self._row(view, now, static or {}, pos_of, names)
            if row is None:
                skipped["no_stop_position"] = skipped.get("no_stop_position", 0) + 1
                continue
            unplaced += row["held"]
            row["live"] = run.live
            self._hold(row)
            row.update(train=run.run["number"], call=call_index(run),
                       calls=[names.get(c[0], "") for c in run.run["calls"]])
            rows.append(row)
        self.rows = {r["key"]: r for r in rows}
        self._along = {k: v for k, v in self._along.items() if k in self.rows}
        self.skipped, self.unplaced = skipped, unplaced
        return rows

    def _hold(self, row: dict[str, Any]) -> None:
        """Keep a train where it was last drawn when its times now put it a little behind that."""
        line, s, sign = row["line"], row["s"], row["way"]
        if line is None or s is None:
            self._along.pop(row["key"], None)
            return
        last = self._along.get(row["key"])
        if last is not None and last[0] is line and sign and (last[2] or not row["live"]) and 0.0 < (last[1] - s) * sign < HELD_BACK_M:
            s = last[1]
            lat, lon = point_at(line, s)
            row.update(lat=round(lat, 6), lon=round(lon, 6), s=s, moving=False, course=bearing(
                point_at(line, s - sign * COURSE_SPAN_M), point_at(line, s + sign * COURSE_SPAN_M)))
            self.waiting += 1
        self._along[row["key"]] = (line, s, row["live"])


def read(timetable: Timetable, runs: DanishRuns, clock: Callable[[], float]) -> tuple[list[dict[str, Any]], dict | None]:
    """One poll: (rows, the timetable they were drawn from). Blocking: the executor."""
    now = clock()
    static = timetable.refresh(now)
    return runs.poll(static, now), static
