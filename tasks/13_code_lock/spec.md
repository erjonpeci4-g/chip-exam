A door lock with the secret code 3, 1, 4, 2.

- At each rising clock edge where `press` is 1, the digit on `key` is entered. When `press` is 0 nothing changes.
- Digits are taken in groups of four. When the fourth digit of a group is entered, the group is checked: it is right only if the four digits were 3, 1, 4, 2 in that order. A wrong digit is not reported before the group is complete.
- `open` becomes 1 after a right group. It goes back to 0 at the next press, and that press is the first digit of a new group.
- `fails` counts wrong groups in a row. A right group sets it back to 0.
- When `fails` reaches 3, `alarm` becomes 1. From then on every press is ignored, `fails` stays 3 and `alarm` stays 1 until reset.
- After reset the lock is closed, no digits are entered and `fails` is 0.
