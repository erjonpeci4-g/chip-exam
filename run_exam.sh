# The whole exam, in turns of at most 85 minutes on the graphics card. Start it again if it stops: it goes on where it was.
turn() { python ../gpu.py chip-exam python -m exam.run_models $1 exam --attempts $2 --style guide --minutes $3 >> exam.log 2>&1 || echo "FAILED $1" >> exam.log; }
turn qwen2.5-coder-1.5b 5 30
turn qwen2.5-coder-3b 5 40
turn qwen2.5-coder-7b 5 80
turn qwen3.5-4b 5 80
turn qwen3.5-4b-thinking 4 80
turn qwen3.5-4b 5 80
turn qwen3.5-4b-thinking 4 80
turn qwen3.5-4b 5 80
turn qwen3.5-4b-thinking 4 80
turn qwen3.5-4b-thinking 4 80
turn qwen2.5-coder-1.5b 5 60  # a model that stopped early gets a second chance
grep -v gpu exam.log
