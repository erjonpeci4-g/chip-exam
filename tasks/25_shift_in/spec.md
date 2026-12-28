Receive bytes from another chip over three wires (like SPI).

`sclk`, `cs_n` and `mosi` are ordinary inputs, looked at only at the rising edges of `clk`.

- The circuit remembers the value `sclk` had at the previous edge of `clk`. After reset the remembered value is 0. It is updated at every edge, whatever `cs_n` is.
- At an edge where `cs_n` is 0, `sclk` is 1 and the remembered value is 0, one bit is read from `mosi`. Bits arrive highest first.
- When the eighth bit of a byte is read, `data` becomes that byte and `ready` is 1 for the one clock after this edge. Then the next byte begins.
- At an edge where `cs_n` is 1, the bits of an unfinished byte are thrown away and no bit is read. `data` keeps its value.
- `bits` is how many bits of the current byte have been read so far (0 to 7).
- After reset `data`, `ready` and `bits` are 0.
