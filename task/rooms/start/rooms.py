"""Bookings for one meeting room."""


class Schedule:
    def __init__(self):
        self._bookings = {}  # booking_id -> (start, end)
        self._taken = set()  # minutes already booked, kept in sync for fast checks

    def book(self, booking_id, start, end):
        if start >= end:
            raise ValueError("start must be before end")
        if booking_id in self._bookings:
            raise ValueError(f"duplicate booking id {booking_id!r}")
        minutes = range(start, end)
        if any(m in self._taken for m in minutes):
            raise ValueError("the room is not free")
        self._bookings[booking_id] = (start, end)
        self._taken.update(minutes)

    def cancel(self, booking_id):
        start, end = self._bookings.pop(booking_id)
        self._taken.difference_update(range(start, end))

    def is_free(self, start, end):
        return not any(m in self._taken for m in range(start, end))
