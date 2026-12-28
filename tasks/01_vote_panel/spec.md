Five judges vote and the chair can block the result. The circuit has no clock: outputs follow the inputs directly.

- `yes[i]` is 1 when judge i votes yes. `veto` is 1 when the chair blocks the result.
- `count` is how many of the five judges vote yes (0 to 5). The veto does not change it.
- `passed` is 1 when at least three judges vote yes and there is no veto.
- `unanimous` is 1 when all five judges vote yes and there is no veto.
