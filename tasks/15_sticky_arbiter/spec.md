Four machines share one printer. Whoever has it keeps it until the job is done.

- `req[i]` is 1 while machine i wants the printer or is still using it.
- `grant` has at most one bit set and changes only at a rising clock edge. After reset it is 0000.
- At each edge: if the machine that has the grant still has its `req` at 1, it keeps the grant. Otherwise the grant goes to the asking machine with the lowest number, or to nobody (0000) if no machine is asking.
- `busy` is 1 while someone has the grant.
