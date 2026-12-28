Listen for a secret knock: loud, quiet, loud, loud (1, 0, 1, 1).

- At each rising clock edge where `valid` is 1, the bit on `knock` is heard. When `valid` is 0 nothing is heard and the pattern so far is kept.
- `hit` is 1 for the one clock after an edge where the last four heard bits, oldest first, are 1, 0, 1, 1. In every other clock it is 0, also when `valid` was 0 at the edge.
- Patterns may overlap: 1, 0, 1, 1, 0, 1, 1 gives two hits.
- `hits` counts the hits since reset, and stays at 15 once it gets there. It changes at the same edge at which `hit` becomes 1.
- After reset nothing has been heard, and `hit` and `hits` are 0.
