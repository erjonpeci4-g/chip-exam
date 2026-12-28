Dim a lamp by switching it on and off quickly.

- An internal counter goes 0, 1, 2, ... 14 and then starts again at 0, one step at every rising clock edge. So one round takes 15 clocks. After reset it is 0.
- `lamp` is 1 while the counter is smaller than `level`. It follows `level` directly, without waiting for a clock edge.
- So level 0 is always off, level 15 is always on, and level 5 is on for 5 of every 15 clocks.
- `round` is 1 while the counter is 14.
