# Initial C milestone evidence

Actual results are summarized in [validation-results.json](validation-results.json).
They are observations for the pinned original OS and local Linux tools, not
acceptance of every workstream A stage. Raw logs, ELF/map/input manifests and
disposable images remain under ignored `test-results/` at the paths in that file.

| Suite | Observed result |
|---|---|
| Host checks | 13 unittest methods passed, including 250 seeded ELF mutations and implicit host-header rejection |
| C/C-NASM ABI, QEMU 486-no-FPU | O0/O1/O2/O3/Os/Oz passed, each at two different bases with native return |
| C/C-NASM ABI, Bochs i386 | Same six optimization modes and two-base native return passed |
| Numeric oracle | 108 signed/unsigned 64-bit input pairs, quotient and remainder checked for each execution |
| Explicit exit | status 0 passes; status 37 is an incorrect-result failure with two native returns |
| Infinite loop | missing-result-or-timeout failure, no native return, on each emulator |
| Bochs real-mode boundary | VG: read at ffff succeeds; read at 10000 raises #GP |
| Final normal SDK Hello | QEMU and Bochs both status 0 twice, CS 3105 and 3305, native returns twice |

Reproduce the full implemented suite:

```sh
python3 scripts/check-sdk.py --bochs research/bochs/build386/bochs
```

The Bochs executable must have a matching CPU-level-3 build config beside it;
its firmware comes from the existing research source checkout. Without that
environment, QEMU tests can run but Bochs qualification must be reported missing.
Individual commands are in README and the test scripts. Ordinary SDK build:

```sh
python3 scripts/build-sdk.py
tools/pros-clang -O2 --pros-save-temps examples/hello-c/main.c -o build/hello.ple
```

The final Hello has 790-byte common-segment image, 4966-byte PLE and 8192-byte
reserved stack; this does not assert worst-case stack sufficiency. ABI images
with the test-only poisoned-BSS CRT span 15616–19488 bytes. No test modifies
the original OS, LLVM or DCR source checkout; each was clean after validation.

The sentinel regression initially failed at O2 on both emulators. Inspection
showed four-byte call alignment with the otherwise integer-only flags. Explicit
`-mstack-alignment=16` fixed the producer, and the original assertion then passed
at all six optimization levels. The test was not relaxed. An include-isolation
test also exposed that AST checking swallowed Clang diagnostics; the driver now
prints the captured diagnostic, and the test verifies the missing header name.

Still open: private arena, bounded argument edge cases, broader ABI/malformed
input qualification, optional C++/Rust, packaging/integrations and complete
asynchronous/kernel preservation. See PROGRESS for stage-specific scope.

## A2/A4 continuation

See [a2-a4-validation.json](a2-a4-validation.json) for the new C runtime, C++
and Rust experiments. The earlier table is the historical first C milestone.
Current implemented gates, including optional Rust, can be reproduced with:

```sh
python3 scripts/check-sdk.py --rust --bochs research/bochs/build386/bochs
```

This runs the bounded arena, C++ six-level matrix, Rust O2/Os/Oz matrix,
termination/panic/capacity cases and rejection checks alongside C regressions.
Rust and Bochs are explicit dependencies; no missing feature is counted as a
passed test. Full stage gates and standard libraries remain incomplete.
