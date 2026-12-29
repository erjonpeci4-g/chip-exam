# Chip Exam, explained

For Erjon. Plain words, no earlier knowledge needed.

## The idea in one minute

A computer chip is a huge number of tiny switches (transistors). Nobody places them by hand. An engineer writes a text that describes what the chip should do, in a language called **Verilog**, and programs turn that text into switches. AI models can write Verilog too. The question is whether what they write really works.

Chip Exam is an exam for that. A model gets a description ("a door lock with the code 3, 1, 4, 2 ..."), writes the Verilog, and the exam checks it automatically: is it valid code, does it do the right thing, can it be built, and how many transistors does it need?

The harder half of the project is the second question: **how do you know the exam itself is right?** If the tests are weak, wrong designs pass and the scores mean nothing.

## The words you need

- **Clock:** a chip works in steps. A clock signal goes up and down, and at every rise the chip takes one step.
- **Register (flip-flop):** a memory of one bit. It changes only when the clock rises.
- **Reset:** a signal that puts all registers in a known state. A real chip switches on with random values in its registers, so a design that forgets the reset works in simulation and fails in reality.
- **Synthesis:** turning the text into gates (small groups of transistors such as AND and NOT).
- **Latch:** a memory without a clock that appears by accident when the text does not say what a signal should be in every case. Usually a mistake.

## The tools, and why each one was needed

- **Verilator** turns a Verilog design into a fast program, so it can be run and tested. It also says when the text is not valid. Without it there is no test.
- **Yosys** does the synthesis. It answers two questions that Verilator cannot: can this become a chip at all, and how big is it? Some designs run fine in a simulator but describe something that cannot be built.
- **ABC** (it comes with Yosys) does the mathematics. It can prove that two designs give the same outputs for *every* possible input, or find an input where they differ. A test can only try some inputs.
- **Docker** is a closed box with fixed versions of all these tools. The code in the exam is written by AI models, so it runs without network, without access to the laptop, and with limits on time and memory.

## What was built

1. **30 tasks** from easy (count the votes of five judges) to hard (a serial port, a divider, a lift). Each has a description, my own design, a second version of the right behaviour written in Python, a short example test, and a long hidden test.
2. **A grader** with seven possible results: broke the rules, never finished, not valid code, gives wrong results, cannot be built, works but too big, works.
3. **A check of the grader.** I planted bugs in working designs and counted how many the hidden tests catch, and wrote cheating answers that must fail.
4. **The exam.** Five small models that run on the laptop, 20 tasks, 4 or 5 attempts each. First one shot. Then, if the answer fails the short example test, the model sees the compiler message or the example test with every wrong step marked, and tries again, up to three times. It never sees anything from the hidden test.

## How it was tested

The exam had to pass its own exam first.

- **Planted bugs.** Take a design that works and break one small thing: a `<` becomes `<=`, a counter starts at 1 instead of 0. A good hidden test must notice. I wrote 130 such bugs by hand, and a program made 874 more.
- **Bugs that are not bugs.** 13 of these changes make no difference to the behaviour. I did not just assume that: ABC proved it for every possible input. The other 991 are real bugs, and the hidden tests catch **991 of 991**. The short example test alone catches 846, so without the hidden test about one in seven would slip through.
- **Cheats.** 410 answers that try to trick the exam: remember the example test, write the result file themselves, stop the simulation early, work only in the simulator, waste transistors. All 410 get the grade they deserve.
- **Two versions.** The right behaviour exists twice, once in Verilog and once in Python, written in different ways. If they disagree, one of them is wrong.

## The result

Share of designs that work, on 20 chips:

| Model | Attempts | One shot | With feedback | Same number of tries, no feedback |
|---|---|---|---|---|
| Qwen Coder 1.5B | 100 | 0% | 0% | 0% |
| Qwen Coder 3B | 100 | 0% | 0% | 0% |
| Qwen Coder 7B | 100 | 1% (0 to 3) | 6% (0 to 15) | 4% (0 to 12) |
| Qwen 3.5 4B | 100 | 0% | 7% (1 to 14) | 0% |
| **Qwen 3.5 4B, thinking first** | 80 | **5%** (0 to 14) | **16.3%** (4 to 30) | 10% (0 to 25) |

In brackets is the likely range: with 20 other chips of the same kind, the number would probably land somewhere in there.

- The best model gets 1 in 20 right at first and about 1 in 6 after seeing its mistakes.
- **Be careful with "feedback helps".** A model that simply tries again, without being told anything, reaches 10%. So a good part of the gain comes from having more tries. For the rest, 20 chips are too few to be sure.
- All working designs are of easy or medium chips. Nobody solved a hard one.
- Most failures are simple: code that is not valid, or a design that is one clock too late or too early. The thinking model often used up all its space before finishing: 40 of its 80 first answers.
- Of 39 final designs that passed the short example test, 13 failed the hidden test. That is why hidden tests matter.

## What went wrong on the way

- **My first design for "Zeros in front" was wrong.** The Python version disagreed with it, which is exactly why there are two versions.
- **The first hidden tests missed 3 bugs.** All three were wrong starting values after a reset, in the lock and the serial port. The reason was the same each time: every test began in the same way after a reset. Now half of the extra tests start somewhere in the middle.
- **A result that was too good.** In a practice run, feedback took one model from 0% to 25%. In truth its first answers had been cut off by my own length limit, so they could not pass. I raised the limit and threw the numbers away.
- **The mathematical check gave up without saying so.** It answered "unknown" for 159 practice designs. All of them used one common way to write a reset, and my script lost its error message. Now an error stops the run.

- **The grader crashed in the middle of the exam.** One model had written a module with nothing inside, and Yosys leaves such a module out of its report without an error. I fixed it, graded everything again to see that no earlier result changed, and then ran the missing attempts.
- **The mathematical check was fooled once.** A design drove its own input wire. Yosys then set that wire to 0 for both designs, so they looked equal. I found it because the design was obviously wrong when I read it. Fixed, and all proofs were done again.

## The limits

- 20 tasks are few, so the ranges are wide. Look at the ranges, not only at the averages.
- The tasks are small, with one module each. Real chip work has thousands of them, and the hard part is often how they fit together.
- The size is an estimate: gates times textbook transistor numbers. No layout, no speed, no power, no real chip.
- I wrote the tasks, tests and designs with an AI model. My own designs are decent, not the smallest possible.
- "Hidden" means hidden from the models during this exam. If the tasks were published, future models could learn them.

## Ten questions you may get

1. **What does your project do?** It tests how well small AI models design digital chips. Every answer is compiled, tested with hidden tests, turned into gates and measured. And the exam itself is tested with planted bugs.
2. **Why two tools, Verilator and Yosys?** Verilator runs the design, so I see whether it does the right thing. Yosys turns it into gates, so I see whether it can be built and how big it is. A design can pass the first and fail the second.
3. **How do you know your hidden tests are good?** I planted 991 real bugs in working designs and counted how many the tests catch: all of them now. The first version missed 3, and that showed me what was missing in the tests.
4. **What is formal equivalence?** A proof that two circuits give the same outputs for every possible input. A test tries some inputs, a proof covers all. I use it to check my own exam.
5. **Does feedback help the models?** The best one went from 5% to 16%. But trying again without feedback gives 10%, so I cannot claim that the feedback itself is the reason. To know, I would need more chips.
6. **How did you stop the models from cheating?** The hidden tests never enter the loop. The code runs without network in a closed container. I wrote 410 cheats and special failures and checked that each gets the right grade.
7. **How do you measure size?** Yosys turns the design into simple gates. Each gate counts with a textbook number of transistors, for example 4 for a NAND. It is good for comparing designs, not a real chip area.
8. **Why are the scores so low?** These are small models that fit on a laptop, and one wrong clock makes a design wrong. I also checked that the compiler was not too strict: I sent the 733 refused answers through a second tool. It found 4 that describe a right circuit, and all 4 break a rule of the language.
9. **What was the hardest part?** Trusting my own tools. The formal check was wrong twice, once by giving up silently and once by calling a broken design equal. I found both by looking at results that seemed odd.
10. **What would you do next?** More chips, so the ranges get smaller, and larger models for comparison. Then tasks with several modules that have to work together.
