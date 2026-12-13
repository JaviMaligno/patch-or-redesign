# duration

Parses the "time estimate" field of a small task tracker. Users type how long a task
will take and we store it in seconds.

```python
from duration import parse_duration
parse_duration("1h 30m")   # -> 5400
parse_duration("1:02:03")  # -> 3723  (h:mm:ss)
```

- `parse_duration(text: str) -> int` returns the duration in whole seconds.
- A duration is one or more parts, each a number and a unit, with the largest unit first and
  each unit at most once (`2h 10s`, `1 hour 30 minutes`); or a clock time `h:mm` / `h:mm:ss`.
- Units: `h`/`hour`/`hours`, `m`/`minute`/`minutes`, `s`/`second`/`seconds`.
- Letter case and extra spaces do not matter.
- Anything that is not a duration raises `ValueError`.

Run the tests with `python3 -m pytest -q`.
