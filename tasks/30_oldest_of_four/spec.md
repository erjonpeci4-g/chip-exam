A small memory has four places. When a new item needs a place, the one that has not been used for the longest time is given up. Keep track of which one that is.

- At each rising clock edge where `touch` is 1, place number `place` (0 to 3) is used, and becomes the most recently used. When `touch` is 0 nothing changes.
- `oldest` is the place whose last use is the longest ago. `newest` is the place used most recently.
- After reset the order is as if places 0, 1, 2, 3 had just been used in this order: `oldest` is 0 and `newest` is 3.
- `same` is 1 while `touch` is 1 and `place` equals `newest`. It follows the inputs directly, without waiting for a clock edge.
