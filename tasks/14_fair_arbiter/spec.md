Four people share one microphone. Hand it out fairly, one clock at a time.

- `req[i]` is 1 while person i wants the microphone. `grant` has at most one bit set: the person who has it during this clock. It follows `req` directly, without waiting for a clock edge.
- The circuit remembers who was granted last. The search starts with the person after that one and goes round: after person 1 the order is 2, 3, 0, 1. The first person in that order who is asking gets the grant.
- When nobody asks, `grant` is 0000 and the remembered person does not change.
- At each rising clock edge where someone has the grant, that person becomes the remembered one.
- After reset the remembered person is 3, so the search starts with person 0.
