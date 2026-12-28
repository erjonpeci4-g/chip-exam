for m in qwen2.5-coder-7b qwen2.5-coder-3b; do for s in plain reason; do
python ../gpu.py chip-exam python -m exam.run_models $m practice --attempts 3 --style $s --minutes 40 >> practice.log 2>&1 || echo "FAILED $m $s" >> practice.log
done; done; cat practice.log
