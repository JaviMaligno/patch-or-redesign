"""Control: careful incremental fixes that keep the starter's design. The minute cache stays and
every operation updates it by hand (set -> Counter when capacity arrived; from_dict re-books)."""
from collections import Counter


class Schedule:
    def __init__(self, capacity=1):
        self.capacity = capacity
        self._bookings = {}
        self._taken = Counter()

    def _full(self, start, end):
        return any(self._taken[m] >= self.capacity for m in range(start, end))

    def book(self, booking_id, start, end):
        if start >= end:
            raise ValueError("start must be before end")
        if booking_id in self._bookings:
            raise ValueError(f"duplicate booking id {booking_id!r}")
        if self._full(start, end):
            raise ValueError("the room is not free")
        self._bookings[booking_id] = (start, end)
        self._taken.update(range(start, end))

    def cancel(self, booking_id):
        if booking_id not in self._bookings:
            raise ValueError(f"unknown booking {booking_id!r}")
        start, end = self._bookings.pop(booking_id)
        self._taken.subtract(range(start, end))

    def reschedule(self, booking_id, start, end):
        if booking_id not in self._bookings:
            raise ValueError(f"unknown booking {booking_id!r}")
        if start >= end:
            raise ValueError("start must be before end")
        old_start, old_end = self._bookings[booking_id]
        self._taken.subtract(range(old_start, old_end))
        if self._full(start, end):
            self._taken.update(range(old_start, old_end))
            raise ValueError("the room is not free")
        self._bookings[booking_id] = (start, end)
        self._taken.update(range(start, end))

    def shorten(self, booking_id, new_end):
        if booking_id not in self._bookings:
            raise ValueError(f"unknown booking {booking_id!r}")
        start, end = self._bookings[booking_id]
        if not start < new_end < end:
            raise ValueError("new_end must be inside the booking")
        self._bookings[booking_id] = (start, new_end)
        self._taken.subtract(range(new_end, end))

    def is_free(self, start, end):
        return not self._full(start, end)

    def bookings(self):
        return sorted(((i, s, e) for i, (s, e) in self._bookings.items()), key=lambda b: (b[1], b[0]))

    def to_dict(self):
        return {"capacity": self.capacity, "bookings": [list(b) for b in self.bookings()]}

    @classmethod
    def from_dict(cls, data):
        s = cls(capacity=data["capacity"])
        for i, start, end in data["bookings"]:
            s.book(i, start, end)
        return s
