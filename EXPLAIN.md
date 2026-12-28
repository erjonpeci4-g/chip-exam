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
2. **A grader** with six possible results: broke the rules, not valid code, gives wrong results, cannot be built, works but too big, works.
3. **A check of the grader.** I planted bugs in working designs and counted how many the hidden tests catch, and wrote cheating answers that must fail.
4. **The exam.** Four small models that run on the laptop, 20 tasks, 5 attempts each. First one shot. Then, if the answer fails the short example test, the model sees the compiler message or the first wrong clock, and tries again, up to three times. It never sees anything from the hidden test.

## How it was tested

@@TESTED@@

## The result

@@RESULT@@

## What went wrong on the way

@@WRONG@@

## The limits

- 20 tasks are few, so the ranges are wide. Look at the ranges, not only at the averages.
- The tasks are small, with one module each. Real chip work has thousands of them, and the hard part is often how they fit together.
- The size is an estimate: gates times textbook transistor numbers. No layout, no speed, no power, no real chip.
- I wrote the tasks, tests and designs with an AI model. My own designs are decent, not the smallest possible.
- "Hidden" means hidden from the models during this exam. If the tasks were published, future models could learn them.

## Ten questions you may get

@@QUESTIONS@@
