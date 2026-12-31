# Workstream A progress

Active authorization: user requested implementation from TZ plus a working
freestanding Clang program, commits and pushes. The historical research-only
and no-commit instructions are superseded for SDK implementation. Original
OS/DCR/LLVM sources remain read-only; B and C are not implemented.

No whole stage is declared accepted simply because the first C MVP runs.

| Stage | Status | Implemented | Tested | Remaining / blockers | Requirement IDs |
|---|---|---|---|---|---|
| A0 | In progress | Pinned versions/layout/profile; ABI/env/service contracts; native supervisor with readiness, deadline, return and two bases; JSON results | Hello QEMU 486-no-FPU and Bochs i386; external C structure/varargs/function-pointer/division tests QEMU O0/O1/O2/O3/Os/Oz | Full C/NASM sentinel/flags matrix, known-failure fixtures, fresh boundary regression; complete IRQ/firmware audit still open | T04.6, T04.17, T05.1, T07.1, T11.2, T11.4, BK01, BK05 |
| A1 | In progress, closed initial C pipeline works | Bounded ELF parser, strict sections/loads/symbols/relocations, LLD script, input/hash contract, BSS materialization, independent PLE checker, atomic output | Host positive/negative format tests; 250 deterministic mutations; independent PLE byte parser; same Hello at 3105/3305 in both emulators | More adversarial semantic fixtures, exact object-to-link relocation coverage, archive/GC extensions and detailed malformed PLE tests | T04.10, T04.12, T08.1, T11.3, X.LINK.1, X.LINK.2, BK04 |
| A2 | In progress | Native context CRT, bounded ES:SI arguments, BSS clear/poison mode, pros_main/pros_exit, minimal headers/memory functions, nine source-built integer compiler-rt helpers | BSS/data/overlap/zero-length/function-pointer/structure/varargs values; 108 division/remainder oracle cases per optimization and base | Private arena, long argument/exit/canary cases, broader helper/memory boundaries and stack analysis | T04.7, T04.11, T07.1, T09.C, BK05 |
| A3 | Initial nonblocking subset | Checked bounded text with private stack scratch; version; native return; state-saving assembly boundaries | Actual guest text/version and invalid NULL/overlong/embedded-NUL cases | Full sentinel/DF/error-path qualification; files/time remain unaudited; switching/input/system heap unsupported because BK01–03 | T04.14, T04.15, T04.16, BK01, BK02, BK03 |
| A4 | Not started | None beyond historical research | No SDK C++/Rust qualification claimed | Opt-in C++/Rust comes after C gates; does not block C MVP | T09.CXX, T09.R1, T09.R2 |
| A5 | Early scaffold required by A1 | Strict standalone driver, object sidecars, target archive build, response files, compile/preprocess/assembly/dependency paths, saved evidence | Compile modes and explicit unsupported-feature/host-object rejections; hello native execution | Install/package relocatability, external target archives, optional DCR/Make/Ninja/CMake/Meson/Cargo, clean-host validation | T08.4, T01.4, T01.5, X.DCR.2 |

Reproduce with README commands. The first Hello image had 790-byte common
segment image, 4966-byte PLE and 8192-byte stack reservation. ABI tests consume
15180–19260 image bytes depending on optimization. The stack reservation is
not a measured sufficient worst-case bound. Guest and host logs remain in
`test-results/` rather than rewriting the research evidence.

Known original-OS defects remain as documented by research: upper register
corruption by nonconforming asynchronous handlers, foreground sleep/input
interleaving and broken system-free selector/segment convention. No full stable
ABI, arbitrary-source/ELF compatibility, general C conformance, soft floating
point, general allocation, hardware or cross-host support is asserted.

Repository note: pre-existing staged `.gitmodules`/LLVM gitlink and untracked
research/planning files belong to the incoming baseline and are preserved.
Implementation commits select their own files explicitly; research binaries,
images and `research.zip` are not swept into Git.
