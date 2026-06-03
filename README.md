# Agentic AI Memory Safety Defense Assistant

ECE 202 final project demo: a runnable defense pipeline that analyzes vulnerable C/C++ programs, explains likely memory-safety bugs, applies conservative patches, and verifies the result with AddressSanitizer when a C compiler is installed.

## Project Goal

The system acts like a small AI-assisted secure-coding agent:

1. Accept a C/C++ source file.
2. Compile and run it with AddressSanitizer.
3. Capture compiler/runtime output.
4. Detect likely memory-safety issues with static rules.
5. Generate a readable vulnerability explanation.
6. Produce a patched source file.
7. Recompile and rerun the patched program.
8. Write a before/after defense report.

If `clang` or `gcc` is not installed, the static-analysis and patch-generation parts still run. The report will mark the ASan steps as skipped.

## Quick Start

From this folder:

```powershell
py .\memguard.py .\examples\stack_overflow.c
py .\memguard.py .\examples\use_after_free.c
py .\memguard.py .\examples\out_of_bounds.c
```

Reports and patched files are written to:

```text
reports/
```

Build outputs are written to:

```text
build/
```

## Example Output

For `examples/stack_overflow.c`, the tool detects an unchecked `strcpy`, explains why it can overflow a stack buffer, replaces it with a bounded `snprintf`, then reruns the patched version if ASan is available.

## Architecture

```text
C/C++ source
    |
    v
Source intake
    |
    +--> AddressSanitizer compile/run
    |
    +--> Static vulnerability scanner
             |
             v
       Finding classifier
             |
             v
       Explanation generator
             |
             v
       Patch generator
             |
             v
       Patched source
             |
             v
       ASan verification + Markdown report
```

## Course Connection

This project connects directly to memory safety defenses:

- Spatial memory safety: preventing out-of-bounds reads/writes.
- Temporal memory safety: preventing use-after-free and dangling pointers.
- Defense in depth: combining runtime sanitizers with static source checks.
- Secure coding: replacing unsafe APIs and validating memory operations.

## Demo Script

1. Show the vulnerable source in `examples/`.
2. Run `py .\memguard.py .\examples\stack_overflow.c`.
3. Open the generated report in `reports/stack_overflow_defense_report.md`.
4. Show the patched source in `reports/stack_overflow_patched.c`.
5. Repeat for the other two examples.

## Limitations

This is a classroom prototype, not a production verifier. The patch rules are intentionally conservative and target small examples that demonstrate memory-safety concepts. Real-world C/C++ remediation should combine stronger static analysis, fuzzing, code review, and regression tests.
