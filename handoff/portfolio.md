# Chip Exam: for the portfolio and the video

**One line:** An exam that finds out whether small AI models can design a digital chip that really works, and that tests itself too.

**Three numbers**
1. **5% to 16%.** Designs that work, by the best small model (Qwen 3.5 4B, thinking first), at first and after seeing its own mistakes. 20 chips it was not tuned on, 4 answers each, hidden tests. Gain 11.3 points, likely range 2.5 to 22.5. Always say next to it: simply trying again without feedback reaches 10%.
2. **991 of 991** bugs planted in working designs were caught by the hidden tests. The short example test alone catches 846.
3. **1,663 answers graded twice,** the same result in every field.

**The finding to share:** 13 of 39 designs that passed the short example test failed the hidden one. An AI answer that passes the test you showed it is not yet right.
Limits: small models that run on a laptop, 20 small chips, one exam.

**A good second one:** a design that passes can still fool the checker. My mathematical check once called a broken design equal to mine, because the design had switched off its own input. Reading the odd result by hand found it.

**Good picture for the video:** the round wafer, every square one answer, switching from "First answer" (4 squares work) to "After seeing its mistakes" (13 work). In "Test your own design" with a broken one, the people counter goes to 101 in a room for 100.

**Built with:** Verilog, Verilator, Yosys, ABC, Python, C++, Docker, llama.cpp, Qwen models in 4 bits.

**Download:** `dist/chip-exam.zip` (made by `python make_zip.py`), 0.9 MB. First start downloads nothing; needs Python 3.11. Testing your own design needs Docker and downloads about 500 MB the first time.

**Must be credited:** Verilator, Yosys, ABC, Qwen models, font Chakra Petch (OFL).

**Don't say:** that feedback is proven to help (trying again explains much of it); that it is the first exam of this kind; that a real chip was made; that the size is a real chip area; that it says anything about large models; that it is paid or professional work.

`demo.json`: all totals, the wafer of the best model with every try, and five full examples (two that end right, three misses) with code, feedback and signals.
