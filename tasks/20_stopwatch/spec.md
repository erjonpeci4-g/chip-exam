A two-digit stopwatch that counts seconds from 00 to 59.

- `tens` (0 to 5) and `ones` (0 to 9) are the two decimal digits shown. After reset they are 0 and the watch is stopped.
- All of this happens at a rising clock edge, using the value `running` had just before the edge:
  - if `running` is 1 and `tick` is 1, the time goes up by one second. After 59 comes 00.
  - if `running` is 0 and `clear` is 1, the time becomes 00. While running, `clear` is ignored.
  - if `button` is 1, `running` flips: a stopped watch starts, a running watch stops.
- These can happen at the same edge. For example `tick` and `button` together on a running watch count one last second and stop it.
