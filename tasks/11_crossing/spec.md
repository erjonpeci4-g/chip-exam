A traffic light with a button for people who want to cross.

- The light goes through three phases: green, then yellow, then red, then green again. After reset it is at the first clock of green.
- `button` is remembered: if it is 1 at any rising clock edge, during any phase, a request is waiting. The request is cleared at the edge where red begins (a button press at exactly that edge is cleared too).
- Green lasts at least 8 clocks. At the 8th edge of green and at every edge after it, green ends if a request is waiting or `button` is 1 at that edge. Otherwise green goes on.
- Yellow lasts exactly 2 clocks. Red lasts exactly 5 clocks.
- `car` is 0 during green, 1 during yellow and 2 during red. `walk` is 1 during red.
- `wait_light` is 1 while a request is waiting.
