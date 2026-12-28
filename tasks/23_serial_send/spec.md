Send a byte over a single wire (a serial port with even parity).

- The wire `line` is 1 when nothing is sent. After reset `line` is 1 and `busy` is 0.
- At a rising clock edge where `send` is 1 and `busy` is 0, the byte on `data` is taken, `busy` becomes 1 and sending begins right after this edge. While `busy` is 1, `send` and `data` are ignored.
- A byte is sent as 11 bits, and each bit stays on `line` for exactly 4 clocks:
  1. a start bit, 0
  2. the eight data bits, lowest bit first
  3. a parity bit: 1 when the byte has an odd number of ones, else 0
  4. a stop bit, 1
- `busy` is 1 for exactly these 44 clocks. The next byte can be taken at the first edge where `busy` is 0.
