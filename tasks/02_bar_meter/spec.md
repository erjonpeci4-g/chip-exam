A row of eight lights shows a level, like the meter on a stereo. The circuit has no clock: outputs follow the inputs directly.

- `level` is the level to show. Values above 8 count as 8.
- When `dot` is 0, the lowest `level` lights are on: level 0 lights nothing, level 3 gives `led` = 00000111, level 8 lights all eight.
- When `dot` is 1, only the top light of that bar is on: level 3 gives 00000100, level 0 lights nothing.
- `led[0]` is the lowest light.
