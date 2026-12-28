Control a lift in a building with floors 0 to 3.

Outputs: `floor` is where the lift is, `door` is 1 while the door is open, `up` is the direction (1 is up). After reset the lift is at floor 0 with the door closed, `up` is 1 and no calls are waiting.

At each rising clock edge a call for floor i is added to the waiting calls when `call[i]` is 1. Then, using the waiting calls including the new ones, exactly one of these happens, the first that fits:

1. If the door is open: any waiting call for this floor is dropped. The door stays open for 3 clocks in total and closes at the third edge after the one that opened it. It is not held open longer by new calls.
2. If there is a call for this floor: the door opens and that call is dropped.
3. If there is a call further on in the direction of `up` (higher floors when `up` is 1, lower floors when `up` is 0): the lift moves one floor in that direction.
4. If there is any other call: `up` flips and the lift moves one floor in the new direction, at the same edge.
5. Otherwise nothing changes.
