A waiting line for bytes: first in, first out, with room for four.

- After reset the line is empty.
- At each rising clock edge, using the number of stored bytes just before the edge:
  - if `push` is 1 and the line is not full, `din` joins the back of the line. If it is full, `din` is thrown away, even when `pop` is 1 at the same edge.
  - if `pop` is 1 and the line is not empty, the front byte leaves. If it is empty, `pop` does nothing.
- Both can happen at the same edge. On an empty line with `push` and `pop` both 1, only the push happens.
- `front` is the byte at the front, or 0 when the line is empty.
- `count` is the number of stored bytes, 0 to 4. `full` is 1 when it is 4, `empty` is 1 when it is 0.
