# Skills, where they are, and what they did

| Skill | Where | Measured effect |
|---|---|---|
| Automatic grading of chip designs (Verilator, C++ test program) | `exam/grader.py`, `exam/harness.cpp` | 1,663 different exam answers graded twice from the start, the same in every field |
| Synthesis (Yosys) and a size for every design | `exam/grader.py` (`synthesise`) | rejects 90 of 90 planted designs that run in the simulator but cannot be built; the 26 working answers need 0.96 to 1.47 times my transistors |
| Running the finished gates through the same tests | `exam/grader.py` (`simulate`) | part of catching those 90. Among the models' answers, no working design failed because of its gates |
| Mutation testing of the hidden tests | `exam/planted.py`, `exam/audit.py` | 991 of 991 planted bugs caught; the short example test alone catches 846. The first version of the tests missed 3 |
| Formal equivalence check (ABC) | `exam/prove.py` | proves 13 planted changes harmless; 25 of 26 accepted answers equal to my design, 1 not settled; 587 of 587 rejected answers that became gates are really different |
| Two independent versions of every right behaviour | `tasks/*/reference.v` and `golden.py` | found one wrong reference design |
| Closed container for code nobody trusts | `exam/room.py`, `docker/Dockerfile` | no network, read-only, limits on time and memory; 410 of 410 cheats and special failures graded right |
| Agent loop with compiler and test feedback | `exam/run_models.py`, `exam/ask.py` | best model 5% to 16.3%, gain 11.3 points, likely range 2.5 to 22.5 |
| A fair control: the same number of tries without feedback | `exam/score.py` (`again`) | reaches 10%, so 6.3 points are left for the feedback itself, range -6.3 to 18.8: not proven |
| Ranges that respect repeated attempts | `exam/score.py` (`interval`) | draws the 20 chips again, not the 480 attempts |
| Small models run locally in 4 bits | `exam/run_models.py` | five setups, 1,857 answers, one 6 GB graphics card, no cost |

**Real problems the checks caught**
- 3 planted bugs passed the first hidden tests, because every test began the same way after a reset.
- My own answer limit had made a false improvement from 0% to 25% in a practice run. Thrown away.
- The formal check gave up on one kind of reset and did not say so (159 practice designs).
- The grader crashed on a design with nothing inside, in the middle of the exam. Fixed, all earlier verdicts stayed the same.
- The formal check called a design equal that drives its own input. Fixed, and everything was proven again.

**Did not help, or was dropped**
- **Feedback for the two smallest models:** the 1.5B and 3B models solved 0 of 100, before and after.
- **Two other ways to word the feedback** (`plain`, `reason`): not better than `guide` in practice, though the differences are small.
- **The size limit:** "too big" never happened among the models' answers. Who gets a small chip right also gets it compact.
- **Speed and power of the chips:** not measured. That needs a layout, which this project does not make.
