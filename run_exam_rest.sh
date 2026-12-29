# What the first run left open: the 1.5B model, which a fault in the grader had stopped, and spare turns for the slow thinking model.
turn() { python ../gpu.py chip-exam python -m exam.run_models $1 exam --attempts $2 --style guide --minutes $3 >> exam.log 2>&1 || echo "FAILED $1" >> exam.log; }
turn qwen2.5-coder-1.5b 5 60
turn qwen3.5-4b-thinking 4 80
turn qwen3.5-4b-thinking 4 80
turn qwen2.5-coder-1.5b 5 60
grep complete exam.log
