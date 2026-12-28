A stack of at most four 4-bit numbers: the last one put on is the first one taken off.

- After reset the stack is empty and `error` is 0. Everything below happens at a rising clock edge.
- `push` alone puts `din` on top. If the stack already holds four numbers, nothing is stored and `error` becomes 1.
- `pop` alone takes the top number off. If the stack is empty, nothing changes except that `error` becomes 1.
- `push` and `pop` together replace the top number with `din`, and the depth stays the same. If the stack is empty, this is a normal push. Neither case is an error.
- `error` stays 1 until reset.
- `top` is the number on top, or 0 when the stack is empty. `depth` is how many numbers are stored, 0 to 4.
