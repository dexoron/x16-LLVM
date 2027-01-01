# Workstream A progress

Active authorization: user requested implementation from TZ plus a working
freestanding Clang program, commits and pushes. The historical research-only
and no-commit instructions are superseded for SDK implementation. Original
OS/DCR/LLVM sources remain read-only; B and C are not implemented.

No whole stage is declared accepted simply because the first C MVP runs.

| Stage | Status | Implemented | Tested | Remaining / blockers | Requirement IDs |
|---|---|---|---|---|---|
| A0 | In progress | Pinned versions/layout/profile; ABI/env/service contracts; native supervisor with readiness, deadline, return and two bases; JSON results | Hello QEMU 486-no-FPU and Bochs i386; external C/C-NASM structure/varargs/function-pointer/division tests at O0/O1/O2/O3/Os/Oz on both emulators; register/segment/DF and alignment sentinels; Bochs boundary VG; known failures classified | Broader aggregate/flags/exceptional paths; complete IRQ/firmware audit still open | T04.6, T04.17, T05.1, T07.1, T11.2, T11.4, BK01, BK05 |
| A1 | In progress, closed initial C pipeline works | Bounded ELF parser, strict sections/loads/symbols/relocations, LLD script, input/hash contract, BSS materialization, independent PLE checker, atomic output | Host positive/negative format tests; 250 deterministic mutations; independent PLE byte parser; same Hello at 3105/3305 in both emulators | More adversarial semantic fixtures, exact object-to-link relocation coverage, archive/GC extensions and detailed malformed PLE tests | T04.10, T04.12, T08.1, T11.3, X.LINK.1, X.LINK.2, BK04 |
| A2 | In progress | Native context CRT, bounded ES:SI arguments, BSS clear/poison mode, pros_main/pros_exit, minimal headers/memory functions, nine source-built integer compiler-rt helpers | BSS/data/overlap/zero-length/function-pointer/structure/varargs values; 108 division/remainder oracle cases per optimization and base | Private arena and initial allocation functions added; long argument/canary cases, broader helper/memory boundaries and stack analysis remain; zero/nonzero pros_exit return tested on both emulators | T04.7, T04.11, T07.1, T09.C, BK05 |
| A3 | Initial nonblocking subset | Checked bounded text with private stack scratch; version; native return; state-saving assembly boundaries | Actual guest text/version and invalid NULL/overlong/embedded-NUL cases | Full sentinel/DF/error-path qualification; files/time remain unaudited; switching/input/system heap unsupported because BK01–03 | T04.14, T04.15, T04.16, BK01, BK02, BK03 |
| A4 | Restricted experiments implemented, full acceptance pending | Opt-in C++17, checked init_array and bounded destruction; pinned integer Rust core builder and explicit stack-alignment bridges | Independent constructor ordering, automatic/global destruction; selected Rust repr(C)/slice/callback/output cases; see new validation records | Broader ABI/termination/stack qualification; no STL, Rust alloc/std or unadapted Rust-to-C calls | T09.CXX, T09.R1, T09.R2 |
| A5 | Early scaffold required by A1 | Strict standalone driver, object sidecars, target archive build, response files, compile/preprocess/assembly/dependency paths, saved evidence | Compile modes and explicit unsupported-feature/host-object rejections; hello native execution | Install/package relocatability, external target archives, optional DCR/Make/Ninja/CMake/Meson/Cargo, clean-host validation | T08.4, T01.4, T01.5, X.DCR.2 |

Reproduce with README commands. The first Hello image had 790-byte common
segment image, 4966-byte PLE and 8192-byte stack reservation. ABI tests consume
15616–19488 image bytes depending on optimization. The stack reservation is
not a measured sufficient worst-case bound. Guest and host logs remain in
`test-results/` rather than rewriting the research evidence.

Known original-OS defects remain as documented by research: upper register
corruption by nonconforming asynchronous handlers, foreground sleep/input
interleaving and broken system-free selector/segment convention. No full stable
ABI, arbitrary-source/ELF compatibility, general C conformance, soft floating
point, general allocation, hardware or cross-host support is asserted.

Repository note: the first experimental tag includes the incoming planning
documents, research sources/textual evidence and pinned LLVM submodule. Generated
research binaries, disk images, vendor/build trees and `research.zip` remain
local ignored artifacts. The initial C milestone is taggable; complete A0–A5
acceptance and stable kernel ABI remain pending.

## Initial C milestone validation

- 13 host test methods, including positive conversion, independent PLE parsing,
  ELF/header/load/section/relocation/manifest rejection, 250 seeded mutations,
  source/ISA/host-object rejection, implicit include isolation and compile modes.
- Six optimization modes on each of QEMU 486-no-FPU and Bochs CPU-level-3:
  two native launches at distinct bases each, all status zero. Independently
  compiled C and reviewed NASM test adapters check alignment, integer argument
  passing, callee-saved GPRs, ESP, ES/FS/GS and DF for the sampled boundaries.
- Python oracle: 108 signed/unsigned 64-bit input pairs, each quotient and
  remainder checked per guest execution. Poisoned BSS is explicitly cleared.
- Zero exit returns normally; status 37 is classified incorrect-result while
  preserving native return; infinite loop is classified missing-result-or-timeout.
- Bochs boundary regression emits VG: ffff read, 10000 raises #GP.
- An actual defect was found before the sentinel suite passed: integer flags
  alone allowed four-byte call alignment at O2. The producer now explicitly
  uses -mstack-alignment=16, with all six modes passing the unchanged assertion.

These observations close the initial working-program milestone, not all A0–A5
acceptance gates. Full log paths and commands are in docs/validation.md.

## A2/A4 continuation

Implemented bounded arena and C malloc/calloc/realloc/free/abort, without system
heap use; explicit heap symbols and 16-byte margin are checked by the converter.
C++17 has an opt-in driver, sorted/checked constructor pointers, automatic
destruction and 32 global destructor registrations finalized on return/exit.
Rust uses pinned stock rustc, a no-atomics target, source-built core and audited
stack-realignment bridges. Memory references in generated archive members are
redirected to those bridges with recorded provenance.

Important discovered limitation: Rust still uses four-byte outgoing call
alignment on the approved none/code16 triple. Successful values alone did not
qualify a direct C ABI. Unadapted external calls are rejected; an assembly
assertion in the test C callback checks the bridged path. Core O0 exceeded the
bounded ELF parser section count and remains unsupported; the limit was not
raised. Rust accepts only optimization 2/s/z in this experiment.

This starts the standard C runtime surface. Full libc++, Rust alloc/std, files,
threads and hosted services are not implemented. See docs/standard-runtime.md,
docs/cxx-experimental.md and docs/rust-experimental.md for commands and limits.

Continuation validation: 16 host methods pass. Arena/C++ and the original C ABI
pass O0/O1/O2/O3/Os/Oz on both emulators; Rust repr(C)/slice/copy/bridged callback
passes O2/Os/Oz on both. Each run has two native returns at different bases.
Explicit C++ exit, 33 distinct destructor registrations (overflow -7) and Rust
panic (70) return natively with expected results. A separate negative suite
rejects AtomicU32, direct unadapted Rust-to-C calls and selected floating code.
Poisoned-BSS arena/C++ O2 checks passed on Bochs. Exact program hashes and log
paths are in docs/a2-a4-validation.json. Initial C regressions were rerun, not
inferred from earlier results.

## v0.2.0-experimental release

The bounded runtime and opt-in language milestone is tagged as experimental.
Per-language setup/build/run instructions and support limits are collected in
[docs/usage-ru.md](docs/usage-ru.md). This tag does not close all A0–A5 gates,
change the kernel/IRQ qualification, or add STL/Rust alloc/std support.
