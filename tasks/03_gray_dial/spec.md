A rotary knob reports its position in Gray code, where neighbouring positions differ in one bit. Turn it into a normal number. The circuit has no clock: outputs follow the inputs directly.

- `gray` is the Gray code of the position, from 0 to 15. Position n has the code n XOR (n shifted right by one). For example position 2 is 0011 and position 3 is 0010.
- `position` is the position as a normal binary number.
- `north` is 1 when the position is 15, 0 or 1.
