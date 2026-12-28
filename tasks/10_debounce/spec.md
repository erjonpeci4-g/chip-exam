A cheap button flickers when it is pressed. Pass on a change only when it has lasted.

- `clean` is the filtered button. After reset it is 0.
- At each rising clock edge, compare `noisy` with `clean`. When they have been different at 4 edges in a row, `clean` changes to the value of `noisy` at the 4th of those edges.
- If they are equal at an edge, the counting starts again from zero. It also starts from zero after `clean` changes and after reset.
- `waiting` is 1 while the count of different edges so far is 1, 2 or 3.
