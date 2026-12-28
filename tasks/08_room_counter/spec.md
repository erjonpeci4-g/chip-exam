Count the people in a room that holds at most 100.

- After reset the room is empty.
- At each rising clock edge: if `enter` is 1 and `leave` is 0, one person is added, unless there are already 100. If `leave` is 1 and `enter` is 0, one person is removed, unless there are already 0. If both or neither are 1, nothing changes.
- `people` is the current number.
- `full` is 1 while `people` is 100. `empty` is 1 while `people` is 0.
