"""Bookings for one meeting room."""


class Schedule:
    def book(self, booking_id, start, end):
        raise NotImplementedError

    def cancel(self, booking_id):
        raise NotImplementedError

    def is_free(self, start, end):
        raise NotImplementedError
