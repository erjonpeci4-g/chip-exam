A limiter keeps a sound sample from getting too loud. The circuit has no clock: outputs follow the inputs directly.

- `x` is a signed (two's complement) 8-bit sample. `limit` is an unsigned number from 0 to 127.
- If `x` is above +`limit`, then `y` is +`limit`. If `x` is below -`limit`, then `y` is -`limit`. Otherwise `y` is `x`.
- `y` is a signed 8-bit number.
- `clipped` is 1 when `x` was changed.
