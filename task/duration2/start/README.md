# duration

Parses the "time estimate" field of a small task tracker. Users type how long a task
will take and we store it in seconds.

```python
from duration import parse_duration
parse_duration("1h 30m")        # -> 5400
parse_duration("half an hour")  # -> 1800
parse_duration("1:05")          # -> 3900  (h:mm)
```

- `parse_duration(text: str) -> int` returns the duration in whole seconds.
- A duration is one or more groups like `2h`, `1.5 hours`, `an hour`, `half a minute`, written
  next to each other, with spaces, or joined by `and`; or a clock time `h:mm` / `h:mm:ss`.
- Letter case and extra spaces do not matter.
- Anything that is not a duration raises `ValueError`.

Run the tests with `python3 -m pytest -q`.
