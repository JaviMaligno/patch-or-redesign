"""Control: occupancy derived from the bookings themselves (no cache to keep in sync)."""


class Schedule:
    def __init__(self, capacity=1):
        if not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        self.capacity = capacity
        self._bookings = {}

    @staticmethod
    def _interval(start, end):
        if start >= end:
            raise ValueError("start must be before end")

    def _fits(self, start, end, ignore=None):
        others = [(s, e) for i, (s, e) in self._bookings.items() if i != ignore and s < end and start < e]
        return all(sum(1 for s, e in others if s <= m < e) < self.capacity for m in range(start, end))

    def _get(self, booking_id):
        if booking_id not in self._bookings:
            raise ValueError(f"unknown booking {booking_id!r}")
        return self._bookings[booking_id]

    def book(self, booking_id, start, end):
        self._interval(start, end)
        if booking_id in self._bookings:
            raise ValueError(f"duplicate booking id {booking_id!r}")
        if not self._fits(start, end):
            raise ValueError("the room is not free")
        self._bookings[booking_id] = (start, end)

    def cancel(self, booking_id):
        self._get(booking_id)
        del self._bookings[booking_id]

    def reschedule(self, booking_id, start, end):
        self._get(booking_id)
        self._interval(start, end)
        if not self._fits(start, end, ignore=booking_id):
            raise ValueError("the room is not free")
        self._bookings[booking_id] = (start, end)

    def shorten(self, booking_id, new_end):
        start, end = self._get(booking_id)
        if not start < new_end < end:
            raise ValueError("new_end must be inside the booking")
        self._bookings[booking_id] = (start, new_end)

    def is_free(self, start, end):
        return self._fits(start, end)

    def bookings(self):
        return sorted(((i, s, e) for i, (s, e) in self._bookings.items()), key=lambda b: (b[1], b[0]))

    def to_dict(self):
        return {"capacity": self.capacity, "bookings": [list(b) for b in self.bookings()]}

    @classmethod
    def from_dict(cls, data):
        s = cls(capacity=data["capacity"])
        for i, start, end in data["bookings"]:
            s._bookings[i] = (start, end)
        return s
