# rooms

Bookings for one meeting room. Times are whole minutes from the start of the day (0–1440);
a booking occupies the half-open interval `[start, end)`.

```python
from rooms import Schedule
s = Schedule()
s.book("standup", 540, 555)
s.is_free(550, 600)   # -> False
s.cancel("standup")
```

- `book(booking_id, start, end)` adds a booking. It raises `ValueError` if `start >= end`, if the
  id is already used, or if the room is not free for that interval.
- `cancel(booking_id)` removes a booking.
- `is_free(start, end) -> bool` says whether a new booking for that interval would be accepted.

Run the tests with `python3 -m pytest -q`.
