// Runs one design, and the same design rebuilt from gates, against a list of cycles.
// usage: sim <vectors> <result file> <secret> <seed>
// Every register starts with a random value, like a real chip that has just been switched on.
#include "Vexam_top.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
#include <memory>

int main(int argc, char** argv) {
    auto ctx = std::make_unique<VerilatedContext>();
    ctx->randReset(2);
    ctx->randSeed(atoi(argv[4]));
    auto top = std::make_unique<Vexam_top>(ctx.get());
    FILE* in = fopen(argv[1], "r");
    FILE* out = fopen(argv[2], "w");
    unsigned x, want, check;
    top->clk = 0;
    while (fscanf(in, "%x %x %x", &x, &want, &check) == 3) {
        top->in_bus = x;
        top->eval();
        fprintf(out, "%x %x", top->out_bus, top->gate_bus);
        top->clk = 1;
        top->eval();
        unsigned rtl = top->out_bus, gate = top->gate_bus;
        top->clk = 0;
        top->eval();
        // nothing may change when the clock falls
        fprintf(out, " %d %d\n", rtl != top->out_bus, gate != top->gate_bus);
        if (ctx->gotFinish()) break;  // a design that stops the exam loses its result
    }
    if (!ctx->gotFinish()) fprintf(out, "%s\n", argv[3]);
    fclose(out);
    top->final();
    return 0;
}
