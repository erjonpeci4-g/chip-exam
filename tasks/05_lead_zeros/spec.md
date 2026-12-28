Count the zeros in front of a number. The circuit has no clock: outputs follow the inputs directly.

- `count` is how many zeros come before the first 1 in `x`, starting from the top bit `x[7]`. For example 00010110 gives 3 and 1xxxxxxx gives 0.
- When `x` is 0 there is no 1 at all, and `count` is 8.
- `none` is 1 when `x` is 0.
