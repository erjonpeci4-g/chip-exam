Keep the sum of the last four readings of a sensor.

- At each rising clock edge where `valid` is 1, the reading on `x` (an unsigned 8-bit number) is taken in. When `valid` is 0 nothing changes.
- `sum` is the sum of the last four readings taken in, with its full 10 bits. Before four readings have come in, the missing ones count as 0.
- `ready` is 1 once at least four readings have been taken in since reset.
- After reset no readings have been taken in.
