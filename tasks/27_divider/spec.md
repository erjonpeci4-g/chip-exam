Divide two bytes slowly, with a small circuit: one step per clock.

- After reset `busy`, `done`, `quotient` and `rest` are 0.
- At a rising clock edge where `start` is 1 and `busy` is 0, the numbers on `n` and `d` (unsigned) are taken and `busy` becomes 1. While `busy` is 1, `start`, `n` and `d` are ignored.
- `busy` stays 1 for exactly 8 clocks. At the edge where `busy` goes back to 0, `quotient` becomes n divided by d (rounded down), `rest` becomes the remainder, and `done` becomes 1.
- `done` is 1 for one clock only. A new start is accepted at the edge that ends this clock, or at any later edge.
- Dividing by 0 takes the same time and gives `quotient` 255 and `rest` equal to n.
- `quotient` and `rest` keep their old values until the next result is ready.
