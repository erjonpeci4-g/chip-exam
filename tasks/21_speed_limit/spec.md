Allow short bursts of messages, but limit the average speed.

- The circuit holds tokens, at most 8. After reset it holds 8.
- `allow` is 1 while `ask` is 1 and there is at least one token. It follows `ask` directly, without waiting for a clock edge. An allowed message uses up one token at the rising clock edge.
- A timer counts the clocks 0, 1, 2, 3, 0, 1, ... and is 0 after reset. It never stops. At each edge where the timer is 3, one token is added.
- When a token is added and one is used at the same edge, the number stays the same.
- There are never more than 8 tokens: a token added when there are 8 and none is used is lost.
- `tokens` is the number of tokens.
