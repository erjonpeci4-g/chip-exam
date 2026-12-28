A ticket costs 30. The machine takes coins and gives change.

- `coin` is 0 for no coin, 1 for a coin of 5, 2 for a coin of 10, 3 for a coin of 20. After reset the credit is 0.
- At each rising clock edge the coin's value is added to the credit, giving a total. Then:
  - if `cancel` is 1: the machine pays the whole total back as change, gives no ticket, and the credit becomes 0;
  - otherwise, if the total is 30 or more: the machine gives a ticket, pays back the total minus 30 as change, and the credit becomes 0;
  - otherwise the total becomes the new credit, with no ticket and no change.
- `ticket` is 1 for the one clock after an edge that gave a ticket, else 0.
- `change` is the amount paid back at the last edge, for one clock, else 0.
- `credit` is the current credit.
