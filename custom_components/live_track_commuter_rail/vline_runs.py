"""V/Line's commuter trains drawn from their timetable while Transport Victoria's live feed is dead, each along its trip's
own shape and published as the map contract's NO-FIX estimate (06_MAP_CONTRACT.md D3d). No Home Assistant imports. SSOT 32.

Backlog 418, after the feed stopped at 02:37 Melbourne time on 30 December and went on answering HTTP 200:
the map went empty and nothing said why. When the feed is dead, which trains are out and where each is by its times are
saw-livetrack 0.2.57's (vline.TimetableFallback); where a run is drawn along its shape and what is published are
irish_runs.py's, as Perth's and Denmark's are. This module is what differs:

THIN (backlog 424). On 1 January 2027 the feed lived with 3 of 33 trains in it: then the live ones stay live
and only the missing ones are drawn here, each saying "no live position" and not that the feed is down.

ONE ENTRY, TWO SOURCES. Perth's trains are always the timetable's; here a train is live on one poll and the timetable's on
the next, under one identity ("8810-30"), so on one marker. On the poll where a train changes source it is PLACED
(`position_jump`), never slid: the two places are not two fixes of one journey, and a straight slide between them would
leave the tracks. The coordinator makes Fleet forget the train on that poll, so no `previous_*` joins them either.

THE MARK (look A): "Timetable" where the delay goes, half strength, and the reason in the hover
(vline.mark_timetable). A timetable knows nothing of cancellations, so a train drawn here may not be running.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping

from saw_livetrack.vline import mark_timetable

from .irish_runs import IrishRuns


class VLineTimetableRuns(IrishRuns):
    """Per config entry: the timetable's trains of this poll, their calls placed on each trip's shape, and the position
    published last for each. poll() in the executor, publish() on the event loop after Fleet; never both at once."""

    def poll(self, scheduled: Iterable[Any], static: Mapping[str, Any] | None,  # type: ignore[override]
             now: float) -> list[dict[str, Any]]:
        """One row per train, each with where it is drawn (IrishRuns._row). Blocking on the first sight of a trip: run it
        in the executor."""
        self._fresh(static)
        static = static or {}
        pos_of, names = static.get("stop_pos") or {}, static.get("stops") or {}
        rows: list[dict[str, Any]] = []
        self.skipped, self.unplaced = {}, 0
        for run in scheduled:
            row = self._row(run, now, static, pos_of, names)
            if row is None:
                self.skipped["no_stop_position"] = self.skipped.get("no_stop_position", 0) + 1
                continue
            self.unplaced += row["held"]
            row["number"] = run.number
            rows.append(row)
        self.rows = {r["key"]: r for r in rows}
        return rows

    def publish(self, result: dict[str, Any], switched: Iterable[str] = (),  # type: ignore[override]
                dead: bool = True) -> int:
        """The timetable's trains as marked no-fix estimates, and every train that changed source placed, in place, after
        Fleet and everything else that touches a record; how many are the timetable's. `dead`: the whole feed is, not
        these trains' places in it."""
        n = super().publish(result)
        vehicles = result.get("vehicles") or {}
        for vid, rec in vehicles.items():
            if vid in self.rows:
                mark_timetable(rec, dead)
        for vid in switched:
            if vid in vehicles:
                vehicles[vid]["position_jump"] = True
        # A live train's place is not where the timetable would go on from.
        self._last = {v: p for v, p in self._last.items() if v in self.rows}
        return n
