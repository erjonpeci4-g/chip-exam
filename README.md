# Chip Exam

An exam for AI models that design small digital chips. A model gets a description, writes the design in Verilog, and the exam finds out whether it works, whether it can be built, and how many transistors it needs. The exam itself is tested too, so the scores mean something.

@@RESULTS@@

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
bash run_exam.sh        # five models, about 6 hours
python -m exam.score exam guide
python -m exam.build_data
```

## Limits

20 chips is a small exam, so the ranges are wide. The tasks are small single modules. Sizes are transistor estimates, not a layout, and nothing was made in a factory. The tasks, tests and reference designs were written with the help of an AI model.

What already exists and what is different here is in [PLAN.md](PLAN.md). Plain-language explanation: [EXPLAIN.md](EXPLAIN.md). Skills and where they are in the code: [SKILLS.md](SKILLS.md).
