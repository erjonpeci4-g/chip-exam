Pass numbers from a sender to a receiver that sometimes has to pause, without losing any.

A number moves over a connection at a rising clock edge where both `valid` and `ready` of that connection are 1.

- The buffer has room for two numbers and is empty after reset. Numbers come out in the order they went in.
- `in_ready` is 1 while the buffer holds fewer than two numbers. It does not depend on `out_ready` in the same clock.
- `out_valid` is 1 while the buffer holds at least one number. `out_data` is then the oldest number. When the buffer is empty, `out_data` is 0.
- At an edge where `in_valid` and `in_ready` are 1, `in_data` is stored. At an edge where `out_valid` and `out_ready` are 1, the oldest number leaves. Both can happen at the same edge.
- A number stored at an edge is visible at the output right after that edge at the earliest, never in the same clock.
