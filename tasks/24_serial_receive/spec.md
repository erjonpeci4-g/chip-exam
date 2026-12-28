Receive bytes from a single wire (a serial port, 4 clocks per bit, no parity).

The wire `line` is 1 when nothing is sent. A byte arrives as a start bit (0), eight data bits with the lowest bit first, and a stop bit (1), each lasting 4 clocks. The circuit is either waiting or receiving. After reset it is waiting, `data` is 0, and `good` and `bad` are 0.

- While waiting: at a rising clock edge where `line` is 0, receiving begins. Call this edge 0, and number the following edges 1, 2, 3, ...
- At edge 1, `line` is looked at again. If it is 1, it was only noise: the circuit goes back to waiting, with no other effect.
- At edges 5, 9, 13, 17, 21, 25, 29 and 33 the data bits 0 to 7 are read from `line`.
- At edge 37 the stop bit is read, and the circuit goes back to waiting (it can begin again at edge 38).
  - If `line` is 1, `data` becomes the received byte and `good` is 1 for the one clock after this edge.
  - If `line` is 0, `data` keeps its old value and `bad` is 1 for the one clock after this edge.
- `data` changes at no other moment. `good` and `bad` are 0 in every other clock.
