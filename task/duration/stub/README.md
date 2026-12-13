# duration

Parses the "time estimate" field of a small task tracker. Users type how long a task
will take and we store it in seconds.

```python
from duration import parse_duration
parse_duration("5m")  # -> 300
```

- `parse_duration(text: str) -> int` returns the duration in whole seconds.
- Letter case and extra spaces do not matter.
- Anything that is not a duration raises `ValueError`.

Run the tests with `python3 -m pytest -q`.
