# Chip Exam

An exam for AI models that design small digital chips. A model gets a description, writes the design in Verilog, and the exam finds out whether it works, whether it can be built, and how many transistors it needs. The exam itself is tested too, so the scores mean something.

## Results

Share of designs that work, on 20 chips the models were not tuned on. In brackets the likely range.

| Model | Attempts | One shot | With feedback | Same number of tries, no feedback |
|---|---|---|---|---|
| Qwen Coder 1.5B | 100 | 0% | 0% | 0% |
| Qwen Coder 3B | 100 | 0% | 0% | 0% |
| Qwen Coder 7B | 100 | 1% (0 to 3) | 6% (0 to 15) | 4% (0 to 12) |
| Qwen 3.5 4B | 100 | 0% | 7% (1 to 14) | 0% |
| **Qwen 3.5 4B, thinking first** | 80 | **5%** (0 to 14) | **16.3%** (4 to 30) | 10% (0 to 25) |

- **The best small model gets 1 in 20 right at first, and about 1 in 6 after seeing its own mistakes** (gain 11.3 points, range 2.5 to 22.5).
- **Simply trying again gets 10%.** The 6.3 points on top may be luck (range -6.3 to 18.8).
- **No model solved any of the 8 hard chips.** Of the 5 easy ones, the best model solved 60% with feedback.
- **13 of 39 designs that passed the short example test failed the hidden one.** Without hidden tests they would have counted as right.
- **The exam itself:** 991 of 991 planted bugs caught, 410 of 410 cheats graded right. A separate mathematical check found no wrong design among those accepted (25 proven right, 1 not settled).

## How it works

- **30 chips,** easy to hard, each with a clear description, a reference design, a separate Python model of the right behaviour, a short example test and a long hidden test. 10 were used to set up the exam, 20 for the score.
- **Verilator** compiles and runs every design. **Yosys** turns it into gates, and the gates go through the same hidden tests again. That catches designs that only work in simulation.
- **Grades:** broke the rules, never finished, not valid code, wrong results, cannot be built, works but too big (more than 1.5 times my design), works.
- **Feedback loop:** a model that fails the short example test sees the compiler messages or the example test with every wrong step marked and may try again, up to three times. The hidden test is never used in the loop.
- **Second opinion:** ABC tries to prove that an accepted design equals the reference for every possible input, or finds an input where they differ.
- Answers run in a closed container: no network, read-only, limits on time and memory.

## Run it

You need Python 3.11 or newer. Nothing is installed or downloaded.

```
python start.py
```

The page opens at http://127.0.0.1:8041 with all real answers and grades. With Docker running you can also test your own design; the first time, the test tools are downloaded (about 500 MB).

Do everything again from the start (needs Docker, and an NVIDIA card with 6 GB for the models):

```
docker build -t chip-exam-grader:1 docker
python -m unittest discover -s tests
python -m exam.audit
bash run_exam.sh        # five models, about 8 hours
python -m exam.score exam guide
python -m exam.repeat   # grades everything a second time and compares
python -m exam.strict   # did the compiler refuse any right designs?
python -m exam.build_data
```

## Limits

20 chips is a small exam, so the ranges are wide. The tasks are small single modules. Sizes are transistor estimates, not a layout, and nothing was made in a factory. The tasks, tests and reference designs were written with the help of an AI model.

What already exists and what is different here is in [PLAN.md](PLAN.md). Plain-language explanation: [EXPLAIN.md](EXPLAIN.md). Skills and where they are in the code: [SKILLS.md](SKILLS.md).
