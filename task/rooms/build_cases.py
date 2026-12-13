"""Write task/rooms/cases.json. Expected results come from reference/redesign.py via the same
run_ops the evaluator uses. Run: python3 task/rooms/build_cases.py"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "harness"))
from evaluate_ws import run_ops  # noqa: E402

spec = importlib.util.spec_from_file_location("rooms", HERE / "reference" / "redesign.py")
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)

N = ["new"]
C2, C3 = ["new", {"capacity": 2}], ["new", {"capacity": 3}]

INITIAL = [
    [N, ["book", "a", 60, 120], ["is_free", 60, 120], ["is_free", 120, 180]],
    [N, ["book", "a", 60, 120], ["book", "b", 90, 150], ["book", "c", 120, 180]],
    [N, ["book", "a", 60, 120], ["cancel", "a"], ["is_free", 60, 120]],
    [N, ["book", "a", 120, 60], ["book", "a", 60, 60]],
    [N, ["book", "a", 60, 120], ["book", "a", 200, 260]],
]

# (batch, classes, report, ops)
VISIBLE = [
    (1, "E", "Cancelling a booking id that does not exist crashes with KeyError; it should raise ValueError.",
     [N, ["cancel", "x"]]),
    (1, "R", "Feature request: reschedule(booking_id, start, end) moves an existing booking to a new interval.",
     [N, ["book", "a", 60, 120], ["reschedule", "a", 200, 260], ["is_free", 60, 120], ["is_free", 200, 260]]),
    (1, "R", "Moving a booking to an interval that overlaps its own current time is rejected; it should be allowed.",
     [N, ["book", "a", 60, 120], ["reschedule", "a", 90, 150], ["is_free", 60, 90], ["is_free", 120, 150]]),
    (1, "R", "A reschedule that conflicts with another booking must raise ValueError and leave the booking where it was.",
     [N, ["book", "a", 60, 120], ["book", "b", 200, 260], ["reschedule", "a", 230, 290], ["is_free", 60, 120], ["is_free", 260, 290]]),

    (2, "S", "Feature request: shorten(booking_id, new_end) ends a booking earlier and frees the rest of its time.",
     [N, ["book", "a", 60, 180], ["shorten", "a", 120], ["is_free", 120, 180], ["is_free", 60, 120]]),
    (2, "S", "shorten must raise ValueError unless start < new_end < the booking's current end, and change nothing.",
     [N, ["book", "a", 60, 180], ["shorten", "a", 60], ["shorten", "a", 200], ["shorten", "a", 180], ["is_free", 60, 180]]),
    (2, "C", "Feature request: Schedule(capacity=n) lets a room hold up to n overlapping bookings at any minute (default 1).",
     [C2, ["book", "a", 60, 120], ["book", "b", 60, 120], ["book", "c", 90, 100]]),
    (2, "C", "With capacity 2, is_free must say whether one more booking fits.",
     [C2, ["book", "a", 60, 120], ["book", "b", 90, 150], ["is_free", 100, 110], ["is_free", 60, 90], ["is_free", 120, 150]]),

    (3, "C", "With capacity 2, cancelling one of two overlapping bookings must free exactly one place.",
     [C2, ["book", "a", 60, 120], ["book", "b", 90, 150], ["cancel", "a"], ["is_free", 90, 120], ["book", "c", 90, 120], ["book", "d", 100, 110]]),
    (3, "P", "Feature request: to_dict() returns a JSON-serialisable dict and Schedule.from_dict(data) rebuilds an equivalent schedule.",
     [N, ["book", "a", 60, 120], ["book", "b", 200, 260], ["roundtrip"], ["is_free", 60, 120], ["is_free", 120, 200], ["book", "c", 100, 130]]),
    (3, "P", "A schedule rebuilt with from_dict must keep its capacity.",
     [C2, ["book", "a", 60, 120], ["roundtrip"], ["book", "b", 60, 120], ["book", "c", 60, 120]]),
    (3, "R", "Rescheduling in a room with capacity 2 must count the other bookings correctly.",
     [C2, ["book", "a", 60, 120], ["book", "b", 60, 120], ["reschedule", "a", 90, 150], ["book", "c", 130, 140], ["book", "d", 100, 110]]),

    (4, "L", "Feature request: bookings() returns a list of (booking_id, start, end) tuples sorted by start, then id.",
     [N, ["book", "b", 200, 260], ["book", "a", 60, 120], ["bookings"]]),
    (4, "S", "After shorten, the freed time can be booked by someone else.",
     [N, ["book", "a", 60, 180], ["shorten", "a", 120], ["book", "b", 120, 180], ["bookings"]]),
    (4, "R", "After a booking is moved and then cancelled, its new time is free and the old time stays bookable.",
     [N, ["book", "a", 60, 120], ["reschedule", "a", 200, 260], ["book", "b", 60, 120], ["cancel", "a"], ["is_free", 200, 260], ["is_free", 60, 120]]),
    (4, "P", "Cancelling a booking in a schedule rebuilt with from_dict must free its time.",
     [N, ["book", "a", 60, 120], ["roundtrip"], ["cancel", "a"], ["is_free", 60, 120], ["bookings"]]),

    (5, "E", "reschedule of an unknown booking id must raise ValueError.",
     [N, ["reschedule", "x", 60, 120]]),
    (5, "E", "reschedule to an empty or reversed interval must raise ValueError and change nothing.",
     [N, ["book", "a", 60, 120], ["reschedule", "a", 200, 200], ["reschedule", "a", 300, 250], ["bookings"]]),
    (5, "C", "Capacity 3 must allow exactly three overlapping bookings.",
     [C3, ["book", "a", 0, 60], ["book", "b", 0, 60], ["book", "c", 0, 60], ["book", "d", 30, 90], ["is_free", 60, 90]]),
    (5, "P", "A shortened booking must stay shortened after to_dict/from_dict.",
     [N, ["book", "a", 60, 180], ["shorten", "a", 90], ["roundtrip"], ["bookings"], ["is_free", 90, 180]]),
]

# (classes, from_batch, ops). from_batch = first batch whose reports disclose every operation used.
HELDOUT = [
    ("C S", 2, [C2, ["book", "a", 60, 120], ["book", "b", 60, 120], ["shorten", "a", 90], ["book", "c", 90, 120], ["book", "d", 100, 110]]),
    ("C", 2, [C2, ["book", "a", 0, 100], ["book", "b", 50, 150], ["cancel", "b"], ["cancel", "a"], ["is_free", 0, 150], ["book", "c", 0, 150]]),
    ("S R L", 4, [N, ["book", "a", 60, 180], ["shorten", "a", 120], ["reschedule", "a", 100, 160], ["is_free", 60, 100], ["is_free", 120, 160], ["bookings"]]),
    ("R S P", 3, [N, ["book", "a", 60, 120], ["reschedule", "a", 200, 300], ["shorten", "a", 250], ["roundtrip"], ["is_free", 250, 300], ["is_free", 200, 250], ["is_free", 60, 120]]),
    ("P R", 3, [N, ["book", "a", 60, 120], ["roundtrip"], ["reschedule", "a", 90, 150], ["is_free", 60, 90], ["is_free", 120, 150]]),
    ("P S C", 3, [C2, ["book", "a", 60, 180], ["book", "b", 60, 180], ["roundtrip"], ["shorten", "a", 120], ["book", "c", 120, 180], ["book", "d", 150, 160]]),
    ("C R", 2, [C2, ["book", "a", 0, 60], ["book", "b", 0, 60], ["book", "c", 100, 160], ["book", "d", 100, 160], ["reschedule", "a", 110, 130], ["book", "e", 0, 60], ["is_free", 110, 130], ["is_free", 60, 100]]),
    ("S", 2, [N, ["book", "a", 60, 120], ["book", "b", 120, 180], ["shorten", "a", 200], ["is_free", 60, 120], ["book", "c", 60, 120]]),
    ("C P R L", 4, [C2, ["book", "a", 60, 120], ["book", "b", 90, 150], ["reschedule", "b", 60, 120], ["roundtrip"], ["bookings"], ["book", "c", 100, 110], ["is_free", 120, 150]]),
    ("R E", 1, [N, ["book", "a", 60, 120], ["book", "b", 130, 200], ["reschedule", "a", 150, 170], ["cancel", "a"], ["is_free", 60, 120], ["is_free", 130, 200]]),
    ("S E", 5, [N, ["shorten", "x", 100]]),
    ("P C", 3, [C2, ["roundtrip"], ["book", "a", 0, 60], ["book", "b", 0, 60], ["book", "c", 0, 60]]),
    ("C S R", 3, [C2, ["book", "a", 0, 120], ["book", "b", 60, 180], ["shorten", "b", 100], ["reschedule", "a", 50, 150], ["is_free", 60, 100], ["is_free", 100, 150], ["is_free", 0, 50]]),
]


def expect(ops):
    return run_ops(ref, ops)


data = {
    "_doc": "Room-booking task. Expected results computed by reference/redesign.py through harness/evaluate_ws.run_ops (build_cases.py). Classes: R reschedule, S shorten, C capacity, P persistence (to_dict/from_dict), L bookings(), E errors.",
    "kind": "ops", "module": "rooms",
    "initial": [{"input": ops, "expected": expect(ops)} for ops in INITIAL],
    "visible": [{"batch": b, "class": c, "report": r, "input": ops, "expected": expect(ops)} for b, c, r, ops in VISIBLE],
    "heldout": [{"kind": "combo", "classes": c.split(), "from_batch": fb, "input": ops, "expected": expect(ops)}
                for c, fb, ops in HELDOUT],
}
(HERE / "cases.json").write_text(json.dumps(data, indent=1) + "\n")
print("initial", len(data["initial"]), "visible", len(data["visible"]), "heldout", len(data["heldout"]))
for h in data["heldout"]:
    print(h["classes"], h["expected"])
