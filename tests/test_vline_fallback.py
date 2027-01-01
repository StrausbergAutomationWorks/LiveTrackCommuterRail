"""V/Line's commuter trains drawn from their timetable while Transport Victoria's feed is dead (SSOT 32, backlog 418): the
rows, the trains beside live ones, the estimate along the shape, the mark, and a train that changes source. The rules (when
the feed is dead, which trains are out) are saw_livetrack.vline's and tested there.
Run from the repo root: python -m unittest tests.test_vline_fallback
"""

import json
import math
import pathlib
import unittest

from _load import load

from saw_livetrack import vline as lib
from saw_livetrack.gtfs import Fleet
from saw_livetrack.transport_vic import COMMUTER, newest_fix

from test_vline import GEL, T, positions, updates

vl = load("operators.vline")
vr = load("vline_runs")
poll = load("poll")
shapepath = load("shapepath")
attributes = load("attributes")
irish = load("irish_runs")

COMP = pathlib.Path(__file__).resolve().parents[1] / "custom_components" / "live_track_commuter_rail"
DAY = "20261113"
# The line bends at Footscray and again half way: a straight slide would leave it.
LINE = [[-37.818, 144.952], [-37.801, 144.903], [-37.95, 144.60], [-38.144, 144.355]]


def rows(h, m):
    t = h * 3600 + m * 60
    return [[1, "SSS", t, t], [2, "FSY", t + 600, t + 660], [3, "GLG", t + 3900, t + 3900]]


TRIPS = {"01-GEL--5-T0-87%02d" % (51 + 2 * i): rows(10, 10 * i) for i in range(4)}
STATIC = {
    "stops": {"SSS": "Southern Cross Station", "FSY": "Footscray Station", "GLG": "Geelong Station"},
    "stop_pos": {"SSS": LINE[0], "FSY": LINE[1], "GLG": LINE[3]},
    "rail_shapes": [LINE], "trip_shapes": {t: [0, False] for t in TRIPS}, "fetched_at": 1,
    "extras": {"route": {GEL: ["Geelong", "8F1A95", "Geelong - Melbourne"]},
               "trip": {t: [GEL, 0, 0, "0", "Southern Cross", "Geelong"] for t in TRIPS},
               "rows": TRIPS, "runs": {t: [DAY] for t in TRIPS}}}
FIRST = "8751-13"


def off_line_m(lat, lon):
    best = 1e9
    for (a, b), (c, d) in zip(LINE, LINE[1:]):
        k = math.cos(math.radians(lat))
        px, py, qx, qy = (lon - b) * k, lat - a, (d - b) * k, c - a
        t = max(0.0, min(1.0, (px * qx + py * qy) / (qx * qx + qy * qy)))
        best = min(best, math.hypot(px - t * qx, py - t * qy) * 111195)
    return best


class Entry:
    """What the coordinator does for V/Line, step for step, without Home Assistant (coordinator.py, SOURCE_TRANSPORT_VIC)."""

    def __init__(self):
        self.live, self.fall = lib.VLineRuns(), lib.TimetableFallback(COMMUTER)
        self.timed, self.fleet = vr.VLineTimetableRuns(), Fleet()

    def poll(self, now, feed, tu=None):
        table = vl.Timetable(STATIC)
        reports, _ = self.live.update(feed, tu, now, table, newest_fix(feed))
        self.drawn = d = self.fall.step(reports, tu, newest_fix(feed)[0], now, table)
        parts = [*d.reports, *self.timed.poll(d.scheduled, STATIC, now)]
        stops, delays, _ = vl.vline_stops(parts, STATIC, now)
        parsed, timed = vl.parse(parts), self.timed.rows
        obs, _ = poll.fresh_only([o for o in parsed if o.vehicle_id not in timed], now, vl.VLINE.max_fix_age_s)
        obs += [o for o in parsed if o.vehicle_id in timed]
        for vid in d.switched:
            self.fleet.restart(vid)
        r = self.fleet.update(obs, now, next_stops=stops, trip_delays=delays, static=STATIC)
        poll.unstall_stale(r, obs, now, vl.VLINE.stand_max_fix_age_s)
        poll.decorate_all(r, obs, STATIC, vl.decorate)
        shapepath.add_shape_paths(r, obs, STATIC)
        self.n = self.timed.publish(r, d.switched, d.dead)
        return r["vehicles"]

    def die(self, now, tu=None):
        return self.poll(now, positions(("01-GEL--4-T0-8821", -38.2, 144.4, now - 38000)), tu)


class Drawn(unittest.TestCase):
    def test_every_train_marked(self):
        e = Entry()
        v = e.die(T(10, 45))
        self.assertEqual((sorted(v), e.n, e.drawn.event), (["8751-13", "8753-13", "8755-13", "8757-13"], 4, "dead"))
        a = attributes.to_attributes(v[FIRST], "vline")
        self.assertEqual((a["marker_status"], a["marker_fade"]["min"], a["position_source"]), ("Timetable", 0.5, "estimated"))
        self.assertEqual(a["line_name"], "Train 8751 · Geelong - Melbourne · timetable only, live feed down")
        self.assertEqual((a["marker_label"], a["marker_color"], a["next_stop"]), ("GEL", "#902095", "Geelong Station"))
        self.assertEqual((a["train"], a["line"]), ("8751", "GEL"))
        for k in ("fix_latitude", "previous_latitude", "segment_duration_s", "stalled", "delay_min"):
            self.assertNotIn(k, a)
        json.dumps(a)

    def test_an_hour_between_two_stops_is_not_an_old_fix(self):
        # observed_at is when it left Footscray: past the ten minutes a live fix is kept (max_fix_age_s).
        self.assertIn(FIRST, Entry().die(T(10, 55)))

    def test_half_way_along_the_shape_by_the_clock(self):
        rec = Entry().die(T(10, 38))[FIRST]                 # 10:11 to 11:05
        self.assertLess(off_line_m(rec["latitude"], rec["longitude"]), 5)
        self.assertEqual(rec["icon_rotation_basis"], "course")
        line = irish.Line(LINE)
        s, _ = line.project(rec["latitude"], rec["longitude"])
        a, _ = line.project(*LINE[1])
        self.assertAlmostEqual((s - a) / (line.length - a), 0.5, places=2)

    def test_it_slides_along_its_shape(self):
        e = Entry()
        e.die(T(10, 40))
        rec = e.die(T(10, 40, 30))[FIRST]
        self.assertEqual(rec["track_path"][-1], [rec["latitude"], rec["longitude"]])
        self.assertNotIn("position_jump", rec)

    def test_a_trip_with_no_shape_is_held_at_its_stop(self):
        st = {**STATIC, "trip_shapes": {}, "fetched_at": 2}
        r = vr.VLineTimetableRuns()
        d = lib.TimetableFallback(COMMUTER).step([], None, T(1), T(10, 45), vl.Timetable(st))
        got = {x["key"]: x for x in r.poll(d.scheduled, st, T(10, 45))}
        self.assertEqual((got[FIRST]["lat"], got[FIRST]["lon"], r.unplaced), (LINE[1][0], LINE[1][1], 4))

    def test_a_delay_only_from_live_updates(self):
        rec = Entry().die(T(10, 45), updates("01-GEL--5-T0-8751", (3, 480)))[FIRST]
        self.assertEqual((rec["delay_min"], rec["late_threshold_min"]), (8, 6))
        self.assertNotIn("marker_status", rec)
        self.assertEqual(rec["marker_fade"]["min"], 0.5)


class Switching(unittest.TestCase):
    ROW = ("01-GEL--5-T0-8751", -37.95, 144.60)

    def test_a_live_row_takes_its_train_back_placed_not_slid(self):
        e = Entry()
        e.die(T(10, 40))
        rec = e.poll(T(10, 40, 30), positions((*self.ROW, T(10, 40, 20))))[FIRST]
        self.assertAlmostEqual(rec["latitude"], -37.95, places=4)
        self.assertIs(rec["position_jump"], True)
        for k in ("previous_latitude", "track_path", "marker_status", "marker_fade", "position_source"):
            self.assertNotIn(k, rec)
        self.assertEqual(rec["line_name"], "Train 8751 · Geelong - Melbourne")

    def test_its_second_fix_slides_from_its_first_alone(self):
        e = Entry()
        e.die(T(10, 40))
        e.poll(T(10, 40, 30), positions((*self.ROW, T(10, 40, 20))))
        rec = e.poll(T(10, 41, 30), positions(("01-GEL--5-T0-8751", -37.96, 144.587, T(10, 41, 20))))[FIRST]
        self.assertAlmostEqual(rec["previous_latitude"], -37.95, places=4)
        self.assertEqual(rec["segment_duration_s"], 60)
        self.assertNotIn("position_jump", rec)

    def test_from_live_to_the_timetable(self):
        e = Entry()
        e.poll(T(10, 20), positions((*self.ROW, T(10, 20))))
        rec = e.poll(T(10, 40, 1), positions((*self.ROW, T(10, 20))))[FIRST]
        self.assertEqual((rec["position_jump"], rec["marker_status"]), (True, "Timetable"))
        self.assertNotIn("track_path", rec)

    def test_nothing_changes_while_the_feed_lives(self):
        e = Entry()
        v = e.poll(T(10, 40), positions((*self.ROW, T(10, 40))))
        self.assertEqual((sorted(v), e.n, e.drawn.scheduled), ([FIRST], 0, []))
        self.assertNotIn("position_source", v[FIRST])


class Thin(unittest.TestCase):
    """1 January 2027 (backlog 424): a feed that lives with one of four trains in it."""

    def test_the_live_one_stays_live_and_the_rest_are_drawn(self):
        e = Entry()
        for s in range(0, 601, 30):
            now = T(10, 45, s)
            v = e.poll(now, positions(("01-GEL--5-T0-8751", -37.95 - s / 1e4, 144.60, now - 20)))
        self.assertEqual((e.drawn.event, e.drawn.dead, e.n, sorted(v)), ("thin", False, 3, ["8751-13", "8753-13", "8755-13", "8757-13"]))
        for k in ("marker_status", "marker_fade", "position_source"):
            self.assertNotIn(k, v[FIRST])
        rec = v["8753-13"]
        self.assertEqual((rec["marker_status"], rec["position_source"]), ("Timetable", "estimated"))
        self.assertEqual(rec["line_name"], "Train 8753 · Geelong - Melbourne · timetable only, no live position")


class Wiring(unittest.TestCase):
    """The coordinator imports Home Assistant: its source text, as test_vline does."""

    def test_the_branch(self):
        src = (COMP / "coordinator.py").read_text(encoding="utf-8")
        self.assertIn("except (VicAuthRefused, VicKeyRefused):", src)
        self.assertIn("self._say_feed(self._vic_drawn.event)", src)
        self.assertIn("self.fleet.restart(vid)", src)
        self.assertIn("self._vic_timetable.publish(result, switched, self._vic_drawn.dead)", src)
        self.assertIn('translation_key="vline_feed_dead"', src)
        self.assertIn('elif event == "thin":', src)
        self.assertIn('translation_key="vline_feed_thin"', src)

    def test_the_notice_in_every_language(self):
        files = [COMP / "strings.json", *sorted((COMP / "translations").glob("*.json"))]
        self.assertEqual(len(files), 9)
        for f in files:
            issues = json.loads(f.read_text(encoding="utf-8"))["issues"]
            self.assertIn("{name}", issues["vline_feed_thin"]["title"])
            for p in ("{live}", "{trains}", "{since}", '"Timetable"'):
                self.assertIn(p, issues["vline_feed_thin"]["description"], f.name)


if __name__ == "__main__":
    unittest.main()
