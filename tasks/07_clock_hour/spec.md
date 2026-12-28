The hour hand of a 12-hour clock.

- After reset `hour` is 12 and `pm` is 0 (midnight).
- At each rising clock edge where `tick` is 1, the hour moves on: 12, 1, 2, ... 11, 12, 1 and so on. When `tick` is 0 nothing changes.
- `pm` flips when the hour goes from 11 to 12, and at no other moment.
