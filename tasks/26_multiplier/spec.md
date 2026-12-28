Multiply two bytes slowly, with a small circuit: one step per clock.

- After reset `busy` and `done` are 0 and `product` is 0.
- At a rising clock edge where `start` is 1 and `busy` is 0, the numbers on `a` and `b` (unsigned) are taken and `busy` becomes 1. While `busy` is 1, `start`, `a` and `b` are ignored.
- `busy` stays 1 for exactly 8 clocks. At the edge where `busy` goes back to 0, `product` becomes a times b (16 bits) and `done` becomes 1.
- `done` is 1 for one clock only. A new start is accepted at the edge that ends this clock, or at any later edge.
- `product` keeps its old value until the next result is ready: it never shows a half-finished result.
