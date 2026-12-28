Notice the moment a button is pressed and the moment it is let go.

- The circuit remembers the value `btn` had at the previous rising clock edge. After reset the remembered value is 0.
- `pressed` is 1 while `btn` is 1 and the remembered value is 0. It follows `btn` directly, without waiting for a clock edge.
- `released` is 1 while `btn` is 0 and the remembered value is 1, in the same way.
- `held` is the remembered value.
