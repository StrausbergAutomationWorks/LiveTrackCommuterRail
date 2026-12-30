"""DSB S-tog and Lokaltog (SSOT 28): danish_runs.py and operators/denmark.py on the real timetable and the real live times,
and the wiring. Offline. fixtures/rejseplan_commuter_cut_20261214.sqlite.gz: 34 trips cut from the shared client's cache of
Rejseplanen's timetable of 2026-12-14, all seven S-tog lines and all eleven Lokaltog lines, whole rows.
fixtures/siri_et_commuter_20261221.json.gz: the evening peak of 2026-12-21 (datasets 801 and 799), cut to those trips. Both
Rejseplanen, CC BY 4.0."""

import datetime as dt
import gzip
import json
import os
import pathlib
import re
import shutil
import tempfile
import unittest

from _load import COMP, load

from saw_livetrack import rejseplan as rp
from saw_livetrack.gtfs import Fleet

dk = load("operators.denmark")
ops = load("operators")
base = load("operators.base")
runs_m = load("danish_runs")
rail = load("rail")
poll = load("poll")
attributes = load("attributes")
const = load("const")

FIX = pathlib.Path(__file__).resolve().parent / "fixtures"
MSGS = json.loads(gzip.decompress((FIX / "siri_et_commuter_20261221.json.gz").read_bytes()))
MONDAY = dt.date(2026, 12, 21)      # S-tog's reduced week: A, B, C and F only
TUESDAY = dt.date(2027, 2, 2)       # a normal weekday: all seven lines
DIR = tempfile.mkdtemp()
CACHE = os.path.join(DIR, rp.CACHE_NAME)
with open(CACHE, "wb") as _fh:
    _fh.write(gzip.decompress((FIX / "rejseplan_commuter_cut_20261214.sqlite.gz").read_bytes()))


def tearDownModule():
    shutil.rmtree(DIR, ignore_errors=True)


def at(h, m, s=0, day=TUESDAY):
    return rp.service_base(day) + h * 3600 + m * 60 + s


class Client:
    def __init__(self, path=CACHE, version="v1"):
        self._path, self._version = path, version

    def path(self):
        return self._path

    def version(self):
        return self._version


class Drive:
    """The coordinator's own steps for one Danish entry, without Home Assistant."""

    def __init__(self, op_id, live=False):
        self.op = ops.OPERATORS[op_id]
        self.feed = rp.LiveFeed(self.op.dataset, None)
        self.msgs = [(t, b.encode()) for t, b in MSGS[self.op.dataset]] if live else []
        self.timetable = runs_m.Timetable(Client(), self.op.rejseplan_feed)
        self.runs = runs_m.DanishRuns(self.feed)
        self.check = rail.RailCheck(None, self.op.off_rail_m)
        self.fleet = Fleet(styling=self.op.styling)
        self.fleet.on_rail = self.check

    def poll(self, now):
        while self.msgs and self.msgs[0][0] <= now:
            self.feed.inbox.append(self.msgs.pop(0)[1])
        rows, static = runs_m.read(self.timetable, self.runs, lambda: now)
        nxt, delays, extras = self.op.parse_stops(rows, static, now)
        self.check.set_shapes(static)
        out = self.fleet.update(self.op.parse(rows), now, show_parked=False, delays=None, next_stops=nxt, static=static,
                                trip_delays=delays)
        poll.apply_extras(out, extras)
        self.estimated = self.runs.publish(out)
        self.out = out
        return {vid: attributes.to_attributes(rec, self.op.id) | {"at": (rec["latitude"], rec["longitude"])}
                for vid, rec in out["vehicles"].items()}

    def by_train(self, now):
        return {a["train"]: a for a in self.poll(now).values()}


class Look(unittest.TestCase):
    def test_the_decided_colours_and_text(self):
        want = {"A": "#00A4EB", "B": "#50AE30", "Bx": "#ADCE6D", "C": "#F68B1F", "E": "#7670B3", "F": "#FCC019", "H": "#E63511"}
        self.assertEqual(dk.COLOURS["s_tog"], want)
        self.assertTrue(all(dk.black_text(c) for c in want.values()))
        self.assertEqual({k: v for k, v in dk.COLOURS["lokaltog"].items() if v == "#FDAE00"}, {"410": "#FDAE00", "910": "#FDAE00"})
        self.assertEqual(sorted(k for k, v in dk.COLOURS["lokaltog"].items() if v == "#0065AA"),
                         ["110R", "210R", "510R", "710R", "920R", "930R", "940R", "950R", "960R"])
        self.assertFalse(dk.black_text("#0065AA"))
        self.assertTrue(dk.black_text("#FDAE00"))

    def test_the_near_ties_go_the_way_they_were_computed(self):
        def ratio(a, b):
            hi, lo = sorted((dk.luminance(a), dk.luminance(b)), reverse=True)
            return round((hi + 0.05) / (lo + 0.05), 2)
        self.assertEqual((ratio("#7670B3", dk.BLACK), ratio("#7670B3", dk.WHITE)), (4.74, 4.43))
        self.assertEqual((ratio("#E63511", dk.BLACK), ratio("#E63511", dk.WHITE)), (4.88, 4.3))

    def test_every_line_of_both_railroads_has_a_colour(self):
        for op_id in ("s_tog", "lokaltog"):
            for day in (MONDAY, TUESDAY):
                table = rp.load_table(CACHE, op_id, day)
                lines = {r["product"] for r in table["runs"].values()}
                self.assertLessEqual(lines, set(dk.COLOURS[op_id]))
        self.assertEqual({r["product"] for r in rp.load_table(CACHE, "s_tog", TUESDAY)["runs"].values()}, set(dk.COLOURS["s_tog"]))

    def test_toward_kobenhavn_h_until_it_leaves_it(self):
        through = ["Hundige", "København H", "Hillerød"]
        for i, state, want in ((0, "standing", True), (0, "running", True), (1, "standing", True), (1, "running", False),
                               (2, "standing", False)):
            self.assertIs(dk.toward_hub(through, i, state), want, (i, state))
        ends, starts = ["Ballerup", "København H"], ["København H", "Klampenborg"]
        self.assertTrue(dk.toward_hub(ends, 0, "running"))
        self.assertTrue(dk.toward_hub(ends, 1, "standing"))
        self.assertFalse(dk.toward_hub(starts, 0, "standing"))
        self.assertFalse(dk.toward_hub(["Hellerup", "København Syd"], 0, "running"))
        self.assertFalse(dk.toward_hub([], 0, "running"))

    def test_a_station_as_a_rider_says_it(self):
        self.assertEqual([dk.show(n) for n in ("Vanløse (S-tog)", "København H", "")], ["Vanløse", "København H", ""])
        self.assertEqual(dk.hover("s_tog", "A", "614153", ["Køge", "Vanløse (S-tog)"]), "S-tog A 614153 · Køge–Vanløse")
        self.assertEqual(dk.hover("lokaltog", "930R", "", []), "Lokaltog 930R")


class OnTheMap(unittest.TestCase):
    def test_all_seven_lines_on_a_normal_weekday(self):
        d = Drive("s_tog")
        got = {}
        for m in range(0, 104, 2):
            for a in d.poll(at(16, 20) + m * 60).values():
                got.setdefault(a["marker_label"], set()).add((a["marker_color"], a["marker_ring_color"], a["marker_label_color"]))
        self.assertEqual(set(got), {"A", "B", "Bx", "C", "E", "F", "H"})
        for line, looks in got.items():
            c = dk.COLOURS["s_tog"][line]
            filled, white = (c, "#FFFFFF", "#000000"), ("#FFFFFF", c, "#000000")
            self.assertEqual(looks, {filled} if line == "F" else {filled, white}, line)

    def test_lokaltog_has_one_look_and_the_line_as_label(self):
        lines = {dk.label("lokaltog", x): x for x in dk.COLOURS["lokaltog"]}
        self.assertEqual(len(lines), len(dk.COLOURS["lokaltog"]))      # no two lines share a number
        self.assertEqual((lines["930"], lines["910"], dk.label("s_tog", "Bx")), ("930R", "910", "Bx"))
        d = Drive("lokaltog")
        labels = set()
        for m in range(0, 180, 5):
            for a in d.poll(at(16, 0, day=MONDAY) + m * 60).values():
                labels.add(a["marker_label"])
                self.assertNotIn("marker_shape", a)
                c = dk.COLOURS["lokaltog"][lines[a["marker_label"]]]
                text = "#000000" if c == "#FDAE00" else "#FFFFFF"
                self.assertEqual((a["marker_color"], a["marker_ring_color"], a["marker_label_color"]), (c, "#FFFFFF", text))
                self.assertTrue(a["line_name"].startswith("Lokaltog %s %s · " % (lines[a["marker_label"]], a["train"])))
        self.assertEqual(labels, set(lines))

    def test_what_a_train_carries(self):
        d = Drive("s_tog")
        d.poll(at(17, 10))
        a = d.by_train(at(17, 10, 30))["612152"]
        self.assertEqual(a["line_name"], "S-tog A 612152 · Hundige–Hillerød")
        self.assertEqual((a["position_source"], a["operator"], a["in_service"], a["late_threshold_min"]),
                         ("estimated", "s_tog", True, 3))
        self.assertIn("next_stop", a)
        self.assertRegex(a["arrival_estimated_at"], r"\+00:00$")
        # No fix, no slide between fixes, no second tier of late, and no delay the railroad did not say.
        for gone in ("marker_shape", "fix_latitude", "previous_latitude", "previous_observed_at", "segment_duration_s", "stalled",
                     "position_jump", "very_late_threshold_min", "delay_min", "speed_kmh"):
            self.assertNotIn(gone, a)
        self.assertEqual(d.estimated, len(d.out["vehicles"]))

    def test_the_look_changes_when_it_leaves_kobenhavn_h(self):
        d = Drive("s_tog")
        seen = []
        for s in range(0, 75 * 60, 30):
            a = d.by_train(at(16, 50) + s).get("612152")
            if a is not None and (not seen or seen[-1][0] != a["marker_color"]):
                seen.append((a["marker_color"], a.get("next_stop")))
        self.assertEqual([c for c, _ in seen], ["#FFFFFF", "#00A4EB"])
        self.assertEqual(seen[1][1], "Vesterport")

    def test_a_late_train_and_a_cancelled_one(self):
        d = Drive("lokaltog", live=True)
        start, end = MSGS["799"][0][0], MSGS["799"][-1][0]
        delays, live = {}, set()
        t = start
        while t <= end + 30:
            for a in d.poll(t).values():
                if "delay_min" in a:
                    delays[a["train"]] = max(delays.get(a["train"], -99), a["delay_min"])
            live |= {r["train"] for r in d.runs.rows.values() if r["live"]}
            t += 30
        self.assertGreater(len(live), 5)
        self.assertLessEqual(set(delays), live)
        self.assertTrue(any(v >= 3 for v in delays.values()), delays)
        self.assertGreater(d.runs.skipped.get("cancelled", 0), 0)
        self.assertEqual(d.feed.bad, 0)

    def test_the_captured_peak_stays_on_its_lines_and_never_goes_back(self):
        for op_id in ("s_tog", "lokaltog"):
            d = Drive(op_id, live=True)
            t, end = d.msgs[0][0], d.msgs[-1][0]
            last = {}
            moves = 0
            while t <= end + 60:
                d.poll(t)
                self.assertEqual((d.runs.unplaced, d.out["off_rail"] or 0), (0, 0))
                for k, r in d.runs.rows.items():
                    self.assertLess(r["line"].project(r["lat"], r["lon"])[1], 1.0)
                    was = last.get(k)
                    if was is not None:
                        gone = (r["s"] - was[0]) * r["way"]
                        if was[1] and gone < 0:
                            self.assertLess(gone, -runs_m.HELD_BACK_M + 1)
                        moves += gone > 0
                    last[k] = (r["s"], r["live"])
                t += 30
            self.assertGreater(moves, 100)


class Holding(unittest.TestCase):
    """NEVER BACK ALONG THE LINE, on one row by hand."""

    def setUp(self):
        self.r = runs_m.DanishRuns()
        self.line = load("shapepath").Line([(55.6, 12.0), (55.6, 12.5)])

    def row(self, s, live=True, way=1.0):
        return {"key": "1-21", "line": self.line, "s": s, "way": way, "live": live, "moving": True, "course": 0.0,
                "lat": 0.0, "lon": 0.0}

    def drawn(self, *rows):
        for x in rows:
            self.r._hold(x)
        return rows[-1]

    def test_a_little_behind_is_held(self):
        x = self.drawn(self.row(9000.0), self.row(8000.0))
        self.assertEqual((x["s"], x["moving"], self.r.waiting), (9000.0, False, 1))
        self.assertAlmostEqual(x["course"], 90.0, delta=0.5)
        self.assertAlmostEqual(self.line.project(x["lat"], x["lon"])[0], 9000.0, delta=1)
        self.assertEqual(self.drawn(self.row(9100.0))["s"], 9100.0)

    def test_far_behind_is_a_real_move(self):
        self.assertEqual(self.drawn(self.row(9000.0), self.row(9000.0 - runs_m.HELD_BACK_M))["s"], 4000.0)

    def test_the_first_live_times_replace_the_timetable_s_guess(self):
        self.assertEqual(self.drawn(self.row(9000.0, live=False), self.row(8000.0))["s"], 8000.0)
        self.assertEqual(self.drawn(self.row(7000.0))["s"], 8000.0)

    def test_against_the_line_s_order(self):
        self.assertEqual(self.drawn(self.row(5000.0, way=-1.0), self.row(6000.0, way=-1.0))["s"], 5000.0)


class Timetable(unittest.TestCase):
    def test_read_again_at_midnight_and_when_there_is_a_newer_one(self):
        c = Client()
        t = runs_m.Timetable(c, "s_tog")
        a = t.refresh(at(23, 59, day=MONDAY))
        self.assertIs(t.refresh(at(23, 59, 30, day=MONDAY)), a)
        b = t.refresh(at(24, 0, 30, day=MONDAY))
        self.assertIsNot(b, a)
        self.assertNotEqual(a["fetched_at"], b["fetched_at"])
        self.assertIn("2026-12-25", b["table"]["dates"] | {"2026-12-25": 1})
        self.assertEqual(sorted(b["table"]["dates"])[0], "2026-12-21")      # yesterday, for the trains still out
        c._version = "v2"
        self.assertIsNot(t.refresh(at(24, 1, day=MONDAY)), b)
        self.assertEqual(t.info["shapes"], len(b["rail_shapes"]))

    def test_none_before_the_first_download_and_the_last_one_after_a_bad_file(self):
        c = Client(path=None)
        t = runs_m.Timetable(c, "lokaltog")
        r = runs_m.DanishRuns()
        rows, static = runs_m.read(t, r, lambda: at(12, 0))
        self.assertEqual((rows, static, r.skipped), ([], None, {"no_timetable": 1}))
        self.assertIsNone(t.info)
        c._path = CACHE
        good = t.refresh(at(12, 0))
        bad = os.path.join(DIR, "bad.sqlite")
        with open(bad, "wb") as fh:
            fh.write(b"not a database, not at all" * 100)
        c._path, c._version = bad, "v2"
        self.assertIs(t.refresh(at(12, 1)), good)
        c._path = CACHE
        self.assertIsNot(t.refresh(at(12, 2)), good)

    def test_messages_are_taken_before_there_is_a_timetable(self):
        feed = rp.LiveFeed("801", None)
        feed.inbox.append(MSGS["801"][0][1].encode())
        runs_m.DanishRuns(feed).poll(None, MSGS["801"][0][0])
        self.assertEqual(len(feed.inbox), 0)
        self.assertTrue(feed.times.journeys)

    def test_every_train_has_its_shape_in_the_direction_of_travel(self):
        for feed, day in (("s_tog", TUESDAY), ("lokaltog", MONDAY)):
            r = runs_m.DanishRuns()
            d = runs_m.Timetable(Client(), feed).refresh(at(12, 0, day=day))
            for rid, run in d["table"]["runs"].items():
                stops = tuple(c[0] for c in run["calls"])
                line, rev, s_at = r._placed(d, rid, stops, d["table"]["stops"])
                self.assertIsNotNone(line, rid)
                self.assertNotIn(None, s_at, rid)
                self.assertEqual(s_at, sorted(s_at), rid)

    def test_a_cancelled_call_does_not_lose_the_hub(self):
        table = rp.load_table(CACHE, "s_tog", TUESDAY)
        rid = next(i for i, r in table["runs"].items() if r["number"] == "612152")
        run = table["runs"][rid]
        names = [rp.station_name(table["names"][c[0]]) for c in run["calls"]]
        hub = names.index("København H")
        times = [({"stop": c[0]}, 0, 0, True) for k, c in enumerate(run["calls"]) if k != hub]
        view = type("R", (), {"times": times, "run": run, "index": hub - 1})
        self.assertEqual(runs_m.call_index(view), hub - 1)
        self.assertTrue(dk.toward_hub(names, runs_m.call_index(view), "running"))
        view.index = hub
        self.assertEqual(runs_m.call_index(view), hub + 1)
        self.assertFalse(dk.toward_hub(names, runs_m.call_index(view), "standing"))


class Registry(unittest.TestCase):
    def test_the_two_entries(self):
        self.assertEqual([(o.id, o.name, o.dataset) for o in ops.operators_in("DK")],
                         [("s_tog", "DSB S-tog", "801"), ("lokaltog", "Lokaltog", "799")])
        for o in ops.operators_in("DK"):
            self.assertTrue(o.needs_account)
            self.assertFalse(o.needs_key)
            self.assertIsNone(o.static_url)       # StaticTimetable never asks for anything
            self.assertEqual((o.source, o.attribution), (base.SOURCE_REJSEPLAN, rp.ATTRIBUTION))
        self.assertFalse(any(o.needs_account for o in ops.OPERATORS.values() if "DK" not in o.regions))

    def test_the_shared_client_is_the_library_s_reference(self):
        # Byte for byte where the library's clone is at hand; its own text otherwise.
        src = (COMP / "shared_rejseplan.py").read_text(encoding="utf-8")
        self.assertIn("ONE COPY PER INTEGRATION", src)
        ref = pathlib.Path(rp.__file__).resolve().parents[2] / "reference" / "shared_rejseplan.py"
        if ref.exists():
            self.assertEqual(src, ref.read_text(encoding="utf-8"))

    def test_the_manifest_asks_for_live_feed(self):
        m = json.loads((COMP / "manifest.json").read_text(encoding="utf-8"))
        # 0.2.49: saw_livetrack.rejseplan.LiveFeed; 0.2.50 since 2026-12-22 (the Dutch delays); 0.2.57 since 2026-12-29 (V/Line, backlog 418).
        self.assertIn("saw-livetrack[gtfs]>=0.2.57,<0.3", m["requirements"])

    def test_the_account_s_values_are_redacted(self):
        src = (COMP / "diagnostics.py").read_text(encoding="utf-8")
        self.assertIn("TO_REDACT = {CONF_API_KEY, *ACCOUNT_KEYS}", src)
        self.assertEqual(const.ACCOUNT_KEYS, ("tenant_id", "service_account_id", "service_account_password", "subscription"))

    def test_only_this_integration_s_entries_are_read(self):
        src = (COMP / "config_flow.py").read_text(encoding="utf-8") + (COMP / "coordinator.py").read_text(encoding="utf-8")
        self.assertNotIn("live_track_intercity_rail", src)
        self.assertFalse(re.search(r"async_entries\(", src))


if __name__ == "__main__":
    unittest.main()
