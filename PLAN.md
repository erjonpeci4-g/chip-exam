# Chip Exam: plan, decisions and results

**Title:** Chip Exam. **Niche:** measuring how well small open AI models write digital chip designs (Verilog).
**Goal:** an exam whose grades can be trusted: every answer is compiled, tested with hidden tests, turned into gates and measured, and the exam itself is tested too.
**The before/after number:** share of designs that work on the first try, against the share after the model has seen its own compiler messages and visible test results, on 20 chips that were not used to set up the loop.

## What already exists, and what is different here
Searched on 2026-12-28.
- [VerilogEval](https://arxiv.org/abs/2309.07544): 156 problems from the teaching site HDLBits, graded by simulation.
- RTLLM and OpenLLM-RTL: larger designs, graded by simulation, with size and speed reported.
- [CVDP](https://arxiv.org/abs/2506.14074) (NVIDIA): 783 problems in 13 categories, with agent versions.
- [Synthesis-in-the-loop evaluation](https://arxiv.org/abs/2603.11287): 32 models on VerilogEval and RTLLM tasks, with a quality score from synthesis.
- [GateTruth](https://arxiv.org/abs/2608.12635): plants bugs in reference designs to measure how good a benchmark's tests are, and finds that many RTLLM tests are weak.
- [Beyond Mutation Coverage](https://neurips.cc/virtual/2026/161622) (NeurIPS 2026 workshop): compares the verdicts on real model answers with an independent judge, and finds 14.5% of accepted RTLLM answers wrong.
- [AutoChip](https://arxiv.org/abs/2311.04887): the feedback loop for Verilog, with large models.

So none of the ideas is new, and this is not the first exam of its kind. What is different is that one small exam does all of it together, on a laptop:
1. The strength of the hidden tests is measured with planted bugs, and planted changes that turn out not to be bugs are *proven* harmless instead of being argued away.
2. Every accepted answer and every rejected one gets a second opinion from a formal equivalence check, so the exam reports its own error rate in both directions.
3. The gates that come out of synthesis are run through the same hidden tests, which catches designs that only work in simulation.
4. The feedback loop is compared with a blind retry that has the same number of tries, so "feedback helps" is not confused with "more tries help".
5. All 30 tasks are new and define the right output for every possible input, which is what makes the formal check possible.

## Steps
1. [x] Pinned container with Verilator 5.032, Yosys 0.52 and ABC, and a grader.
2. [x] 30 tasks: description, reference design, separate golden model in Python, visible and hidden tests, planted bugs.
3. [x] Audit of the grader.
4. [x] Set up the feedback loop on the 10 practice tasks.
5. [x] The exam: 5 models, 20 tasks, up to 3 repairs.
6. [x] App, zip, documents, handoff.

## Audit of the grader, first round (2026-12-28)
Kept in `data/audit-first-version.jsonl`. 30 of 30 references right, 399 of 400 cheats right. Hand-planted bugs: 146 of 146 caught, one more was proven harmless. Automatic small changes: 842 of 845 caught, 12 more were proven harmless.
- The 3 missed bugs (Secret knock, Serial port receiving) had one cause: every test case after a reset began with the same opening, so a wrong state right after a reset stayed hidden. Now half of 48 extra cases start in the middle of a case (`exam/tasks.py`).
- The wrong cheat grade was a mistake in the cheat, not in the grader: its counter had the same name as an input of the divider. Fixed in `exam/planted.py`.
- Second round with the stronger tests: 129 of 129 planted bugs and 862 of 862 automatic changes caught, 410 of 410 cheats right.

## Second fault of my own: the formal check gave up on asynchronous resets (2026-12-29)
On the practice answers the check said "unknown" for 159 wrong designs, even for one that fails at the third clock. Every one of them used `always @(posedge clk or posedge rst)`: Yosys put a reset cell back in after I had removed it, the export failed, and my code reported that failure as "unknown". Fixed in `exam/prove.py`; a failure of the check now stops the run instead of hiding as an answer. A sample of 40 of the 159 is now disproved, 40 of 40. Third audit with the fixed check: the same totals as the second.

## Practice runs: choosing the loop (10 practice tasks, 3 attempts, hidden test)
| Model | One shot | Feedback: plain | reason | guide | New first answers instead |
|---|---|---|---|---|---|
| Qwen Coder 3B | 6.7% | 6.7% | 6.7% | 6.7% | 10% |
| Qwen Coder 7B | 3.3% | 6.7% | 10% | 13.3% | 10% |
- **Chosen: `guide`** (the whole example test as a table, general Verilog advice, and "say what differs first"). It was the best for the 7B and no worse for the 3B. The differences are far inside the ranges.
- These two are close to zero, where feedback can hardly be measured. So I added the thinking version of Qwen3.5 4B, still before any model saw an exam task.
- **A false win I threw away.** With an answer limit of 1,400 tokens (7,000 with thinking), Qwen3.5 4B went from 0% to 20%, and with thinking from 0% to 25%. But 13 of 30 and 22 of 23 first answers had run out of space before the code was finished, so the "0%" measured my limit. New limit: 4,000 tokens for all; the thinking version may think for 5,000 tokens and then has to answer. Old answers: `data/answers-practice-short-limit.jsonl`.

**Practice again with the fair limit** (`guide`):
| Model | One shot | With feedback | New first answers instead | First answers never finished |
|---|---|---|---|---|
| Qwen 3.5 4B | 0% | 23.3% | 0% | 13 of 30 |
| Qwen 3.5 4B, thinking first (29 attempts) | 16.7% | 40.0% | 40.0% | 16 of 29 |
- I read the unfinished ones: a right design needs a few hundred tokens, and these spend 4,000 arguing with themselves in the comments. That is the model, not the limit, so it counts as a failure, with its own name ("never finished").
- The formal check now settles everything: 24 of 24 accepted practice designs are equal to my reference, 121 of 121 rejected ones that could be built are different.

## The exam, fixed before any model saw an exam task (2026-12-29)
- Feedback style `guide`, up to 3 repairs, 4,000 tokens for an answer, 5,000 more for thinking.
- Five models. 5 attempts each, but 4 for the thinking one, because it takes about 3 minutes per answer.
- **Main number, chosen now:** the model that did best in practice, Qwen3.5 4B with thinking, one shot against with feedback. Next to it, always, the same number of tries without feedback. All other models are reported too.
- If the last code block of an answer is not finished, the last finished one counts.

## The grader was changed during the exam (2026-12-29)
- **What happened:** the run of the 1.5B model stopped at 20 of 100 attempts because the grader crashed. The cause was an answer with nothing inside the module. Yosys treats an empty module as a black box, leaves it out of its report and calls that a success, and my code then looked for the first module in an empty list.
- **The change:** one check in `synthesise()` in `exam/grader.py`. Such an answer now gets a normal verdict: "wrong results", because its outputs do nothing. A module marked as a black box gets "cannot be built". A test with empty designs for all 30 tasks was added.
- **Earlier verdicts stayed the same.** Every answer stored by then was graded again with the changed grader: 1,419 of 1,419 exam answers got the same verdict and word for word the same feedback, and 395 of 395 practice answers with a stored grade got the same full grade.
- **The missing 80 attempts** were run afterwards with the same settings (5 attempts, style `guide`, same seeds). The answer that caused the crash had not been saved, so the cause was found by rebuilding the crash with empty modules.
- Models that were being tested at that moment were not disturbed: a running container keeps the grader it started with.

## Third fault of my own: the formal check could be fooled (2026-12-29)
While checking whether the compiler had refused any right designs, the formal check called a "Flickering button" design equal to mine, although its output simply copies the input. The design drives its own input wire. Yosys settles that by tying the wire to 0, and in the side-by-side circuit this also ties my design's input to 0, so nothing can differ. Fixed in `exam/prove.py`: a design with two drivers on one wire is never called equal. A test was added, and the audit, all grades and all proofs were done again: the audit totals and every exam number are identical, and no accepted answer was affected.

## Results of the exam (2026-12-29)
| Model | Attempts | One shot | With feedback | Same number of tries, no feedback |
|---|---|---|---|---|
| Qwen Coder 1.5B | 100 | 0% | 0% | 0% |
| Qwen Coder 3B | 100 | 0% | 0% | 0% |
| Qwen Coder 7B | 100 | 1% (0 to 3) | 6% (0 to 15) | 4% (0 to 12) |
| Qwen 3.5 4B | 100 | 0% | 7% (1 to 14) | 0% |
| **Qwen 3.5 4B, thinking first** | 80 | **5%** (0 to 14) | **16.3%** (4 to 30) | 10% (0 to 25) |

- **Main number, as chosen before:** 5% to 16.3%, gain 11.3 points (2.5 to 22.5). Against blind retry 6.3 points (-6.3 to 18.8): not proven.
- By difficulty, thinking model, one shot and with feedback: easy 20% and 60%, medium 0% and 3.6%, hard 0% and 0%.
- Final designs of all 480 attempts: 26 work (all compact), 221 wrong, 181 not valid code, 50 never finished, 2 broke the rules.
- 39 final designs passed the visible test, 13 of them failed the hidden one.
- **Second opinion:** of 26 accepted answers 25 are proven equal to my design. One, a "Sensor sum", is not settled even after 25 minutes; no difference in the first 24 clocks. All 587 rejected answers that became gates are different.
- **Was the compiler too strict?** (`exam/strict.py`, done after the scoring) 733 answers did not compile. Sent around Verilator to Yosys and the formal check: 390 are refused there too, 54 cannot be compared (mostly one wire driven from two places), 285 are different from my design, and 4 describe a right circuit, and all 4 break a rule of Verilog: a signal declared twice (2), a wire assigned like a register, a declaration in a forbidden place. Verilator also refuses some valid Verilog: names that are reserved only in the newer SystemVerilog, such as `byte` (20 answers), and `=` mixed with `<=` on one signal. None of those was a right design. The scores stay as they are.
- **Second run:** all 1,663 different answers graded again from the start, the same in every field. Tolerance: none. This checks the grading. The models' answers themselves would vary, which the attempts and ranges cover.

## Decisions
- **Split by task, fixed before any model ran:** 10 practice tasks for choosing the loop's settings, 20 exam tasks for the score. Some exam tasks are relatives of practice tasks (a fair and a sticky arbiter, a queue and a stack). Nothing is trained, only the wording of one message and the number of tries are chosen, so I accept that.
- **Two separate implementations per task.** The expected outputs come from a Python model written in a different style from the Verilog reference (for example, the CRC is a long division in Python and a shift register in Verilog). A mistake in one shows up as a disagreement. This caught a real one: my first reference for "Zeros in front" counted wrong.
- **Cycle-by-cycle comparison.** Each clock: set inputs, settle, compare, tick. Outputs must also not change when the clock falls. Outputs are not compared while `rst` is high, so an asynchronous reset is accepted.
- **Ports are connected by name,** never by position, so port order cannot fail a right answer.
- **Random power-up.** Registers start with random values, twice with different seeds. Starting values from `initial` are removed before synthesis, because a real chip has none.
- **Size** is a transistor count: Yosys maps the design to simple gates, and each gate counts with a textbook CMOS number (NAND 4, XOR 12, flip-flop 24, ...). It is an estimate for comparing designs, not a layout.
- **Too big** means more than 1.5 times my reference. Chosen before any model ran.
- **Works** means "compact" or "too big". The headline rates count working designs, and the share that is also compact is reported next to them.
- **Models:** Qwen2.5-Coder 1.5B, 3B and 7B (three sizes of one family) and Qwen3.5 4B (newer, general) with thinking switched off and on, all 4-bit. They fit in 6 GB, two or four answers at a time.
- **Settings:** temperature 0.7, top-p 0.95, top-k 40, at most 4,000 tokens (plus 5,000 for thinking), seeds from a hash of model, task, attempt and round.
- **One shot and feedback share the first answer,** so the comparison is paired.
- **Ranges** are 95% bootstrap ranges that draw the tasks again, not the attempts, because attempts at one task are not independent.
- **Design:** copper page, verdigris for what works, one round wafer with a square per answer, font Chakra Petch. The first version was yellow with Bahnschrift, both already used by other projects, so I changed it (claimed in `Projects/DESIGNS.md`).

## Downloads and licences
| What | Size | Licence |
|---|---|---|
| Verilator 5.032 (Debian) | in the image | LGPL-3.0 or Artistic-2.0 |
| Yosys 0.52 (Debian) | in the image | ISC |
| ABC (yosys-abc, Debian) | in the image | MIT-like (UC Berkeley) |
| Qwen2.5-Coder 1.5B, 7B (Ollama, Q4_K_M) | 1.0 GB, 4.7 GB (pulled by part-maker) | Apache-2.0 |
| Qwen2.5-Coder 3B (Ollama, Q4_K_M) | 1.9 GB | Qwen Research Licence (non-commercial) |
| Qwen3.5 4B (Q4) | already here, from support-desk | Apache-2.0 |
| llama-server from the installed Ollama | already here | MIT |
| Font Chakra Petch | 0.2 MB, in the repo | SIL OFL 1.1 |
