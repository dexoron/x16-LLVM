# x16-LLVM: research and design (work in progress)

**Status: INCOMPLETE.** This is an initial research checkpoint, not an implementation-ready ABI or a completed response to the terms of reference. In particular, execution on x16-PRos, the full syscall audit, DCR integration, alternative architectures and the remaining required experiments are outstanding. No production implementation is authorized by this document yet.

## Research environment

- CONFIRMED: x16-PRos commit `61f3902e5c4f64377a7341e7f865bb331eb15490`; DCR commit `004ea1a0c15a6f04b5bde8c5e2f4f0e6991dcdcc`; llvm-project commit `392dfff97d29b59d77e5cac6d4b6ef2585fe7117`, tag `llvmorg-23.1.5`.
- CONFIRMED: installed clang and LLD report 23.1.5. At the later checkpoint NASM 3.02 and QEMU 11.1.3 (both i386 and x86_64 system emulators) are available. Earlier they were not on PATH.
- CONFIRMED: x16-LLVM has no initial commit: `.gitmodules` and the LLVM submodule were already staged before this work. Do not disturb them. No commits or pushes were performed.

## Initial OS observations

- CONFIRMED: `src/kernel/features/ple/ple.asm` `ple_load` loads a whole file into a heap allocation, validates the PLE signature and version 1, and resolves entry and stack IDs by adding paragraph-aligned file offsets to the allocation's base segment. Entries are identifiers and file offsets, not ELF sections. The loop does not apply ELF relocations. The loader's full validation and bounds properties still need auditing. See lines 120–230.
- CONFIRMED: PLE header constants and table layout are in that same file, lines 8–30, and explained in `src/kernel/features/ple/README.TXT`. The table begins at file offset `0x1040`; each entry has a 16-bit ID, 32-bit file offset and 16-bit size. All multi-byte fields need independent verification against writer macros before treating the format specification as complete.
- CONFIRMED: `src/kernel/features/sched.asm` `sched_task_create_from_ple`, lines 110–174, sets DS to entry CS, ES to kernel data, SI to the command-line pointer, SS:SP to the PLE stack, and constructs a 16-bit far-return frame. Upper halves of 32-bit registers are not initialized there.
- INFERRED: a conventional C pointer to a local object requires particular care if SS differs from DS: an address calculated relative to SS and later dereferenced through DS can point elsewhere. A PLE layout and startup that establish a single segment for code/data/stack are a possible research direction, not yet validated against loader allocation and limits.
- CONFIRMED: `src/kernel/kernel.asm` lines 11–30 defines `pusha`/`popa` as 16-bit individual register operations. `sched_yield` saves SS:SP and restores DS, ES and those 16-bit registers (`src/kernel/features/sched.asm`, lines 234–262). `int23_handler` uses the same macros and routes functions 0x13 and 0x14 to yield/sleep (`src/kernel/features/api/api_sys.asm`, lines 62–100, 235–241). This is not a full 32-bit register, FS/GS or FPU context save.
- INFERRED: generated code must not be assumed safe across task switches: upper register halves, FS/GS and floating-point state can be shared or clobbered. Whether a carefully constrained adapter can safely preserve all required state across every relevant transition remains untested. Interrupt and BIOS paths also require auditing.
- CONFIRMED: kernel heap range is expressed as paragraph segments `0x3000` through `0xA000` exclusive in `src/kernel/features/memory.asm` lines 6–8; this is a shared allocator, not a guarantee of available contiguous space. Allocation ownership and maximums require further study.

## Initial LLVM and linker experiment

Reproduce with `cd research/initial && ./run.sh`. Sources, emitted LLVM IR, assembly, ELF object, linked ELF, disassembly, relocation dumps, script and version output are retained there. Expected: commands succeed and produce ELF32-i386 object and linked image; actual: succeeded with the installed LLVM/LLD 23.1.5 and GNU objdump. They have **not** been executed as x16-PRos applications.

- CONFIRMED: `clang -target i386-unknown-none-elf -m16` emits target `i386-unknown-none-code16`, DataLayout `e-m:e-p:32:32-p270:32:32-p271:32:32-p272:64:64-i128:128-f64:32:64-f80:32-n8:16:32-S128`, and `.code16`. This is not a 16-bit C pointer ABI.
- CONFIRMED: at `-O0` the test emits operand/address-size overrides, 32-bit stack frames, `calll` and `retl`; e.g. bytes `66 55` for `push ebp`, `67 66 8b 45 08` for a 32-bit load through EBP, and `66 c3` for the return. The return is distinct from the 16-bit `retf` required at the OS entry boundary.
- CONFIRMED: this invocation emits both SSE `movsd`/`addsd` and x87 `fldl` for the double test. No CPU or context-switch support for these instructions is established; flags and alternate code-generation modes require separate experiments.
- CONFIRMED: the object contains `R_386_16` references to data and `R_386_PC32` for a call. LLD accepted the simple linker script and `--emit-relocs` and retained these relocation records. This does not establish correct PLE conversion or segmented relocations.
- BLOCKER: an application entry/exit adapter, initialization of full ESP and a coherent DS/SS pointer model are needed before execution can be considered correct. An unsafe guess at an ABI would hide critical problems.
- PROPOSED: assess unmodified Clang/LLD with a bounded single-segment MVP, an ELF-to-PLE converter that validates relocation types, and explicit OS-boundary adapters. This is a hypothesis, not a selected or verified architecture. Near/far pointers, stack sharing, runtime code generation, task transitions and conversion need tests before any commitment. No conclusion yet that LLVM, LLD or x16-PRos changes can be avoided.

## Next research and handoff

1. Audit `ple.inc`, loader bounds, allocator, task entry and exit, segment layout, SYS and FS handlers with precise citations; map actual memory ownership and syscall clobbers.
2. Provide assembler and QEMU by a permitted reproducible route, or document the precise obstruction. Build minimal 16/32-bit entry adapters and test PLE under the unmodified OS, including local pointers and two tasks with distinctive upper register and FPU state. Capture real execution results with timeouts.
3. Expand compilation and disassembly tests to every case in TZ.md, including C/NASM interop, structs, globals, arrays, function pointers, multiple segments, syscall transitions and Rust custom targets. Distinguish compile-only from runtime results.
4. Investigate ELF relocations, link scripts, archives, LTO, absolute/segment-dependent references and PLE conversion; compare LLD variants and alternatives. Inspect LLVM source and document exact change points when needed.
5. Audit DCR commit and validate a prospective configuration before presenting it as supported. Compare architecture alternatives, complete the specified ABI only after its assumptions are supported, and write all sections and the implementation roadmap requested in TZ.md.
6. Recheck both original repositories and LLVM source status, and leave the pre-existing x16-LLVM index intact. Do not commit or push.

## References

- Clang Users Manual, x86 16-bit output support: https://github.com/llvm/llvm-project/blob/llvmorg-23.1.5/clang/docs/UsersManual.md
- Source locations above refer to the pinned local commits. Experiment: [research/initial/run.sh](research/initial/run.sh), [probe.c](research/initial/probe.c), [probe.dis](research/initial/probe.dis), [probe.linked.txt](research/initial/probe.linked.txt).


## Runtime research checkpoint (2026-12-31)

**Status: research remains incomplete; the following is not a production ABI.** Original x16-PRos was built with `./build-linux.sh -quiet -no-music -no-txt` (exit 0; `research/os-build.log`). The QEMU test uses a copy of the resulting floppy image, with only the first-boot setting and test binaries changed on that copy. NASM 3.02, QEMU 11.1.3, Clang and LLD 23.1.5 were available. The OS source tree was not edited.

### Program execution and entry

- CONFIRMED: `programs/PLE/ple.inc`, `PLE_END`, explicitly supports a single shared code/stack segment when `PLE_FULL_SEGMENT` is selected; the stack SP is `0xfffe` and entry and stack IDs are both zero. `sched_task_create_from_ple` sets CS/DS to the entry segment and SS to the stack segment, so this layout starts with CS=DS=SS. The initial 16-bit return frame is at SS:`SP=0xfffa` after iret, with a far return to the kernel. ES:SI contains OS command line, per scheduler source. The complete usable range and ownership of the argument buffer still require auditing.
- CONFIRMED: an initial test built from `research/runtime/main.c`, `crt.asm`, `link.ld` and `pack.py` ran in the original OS under QEMU i386. The guest printed `LLVM C PASS`, returned to the shell, and QEMU's debug port recorded `P!`. It tested a direct C call, stack-based arguments, a pointer to a local, modification through the pointer, an initialized global and static object, comparison and return. The screenshot is `research/runtime/after.png` from the first passing run; screenshots are regenerated on subsequent runs. This validates only the exercised path, not arbitrary C or the ABI as a whole.
- CONFIRMED: `research/runtime/pack.py` is a narrow experiment for a linked single-segment binary; it does not parse ELF, validate every relocation, implement general conversion, or enforce all bounds and collision constraints. Do not treat it as a production converter. `link.ld` bounds the linked sections, and ELF debug/relocation records are inspected separately.
- PROPOSED: the runtime experiment aligns ESP to 16 before calling C, saves and restores the original PLE return SP, clears its BSS and uses 32-bit calls/returns across its C boundary. This experiment is intentionally minimal: register preservation on **every** system call, ES:SI argument handling, exit status, stack overflow, asynchronous interactions, destructors and robust memory management remain to be designed and tested. A full-size shared segment also consumes at least one full segment worth of heap even for a tiny program.

### Context switching and hardware

- CONFIRMED: an instrumented second task sets the high half of EBX to a different value and yields. When the main task yields through `int 23h/AH=13h` without a full-width adapter, it observes EBX corrupted (`y` in `PSTCy!`; `C` is emitted by the second task). The scheduler frame saves only 16-bit register values. A variant wrapping that specific yield with `pushad`/`popad` preserved EBX in the tested scenario (`A` in `PSTCyA!`). This is not a proof of safety for all general registers, ESP high bits, FS/GS, FPU, nested calls, or independently written tasks.
- CONFIRMED: in the same limited test, EBX survived `int 23h/AH=00h` (`S`), and a busy loop (`T`); the first busy-loop version did not independently verify that a hardware interrupt actually occurred. See the latest test source and results before interpreting a later run. It is not evidence that all system calls or interrupts preserve all high halves.
- BLOCKER: an ABI permitting ordinary compiler-generated code to yield directly is demonstrably unsafe with competing tasks; a full boundary adapter and a policy for extended stack/segment/FPU state are required, with tests across each potentially yielding path. Whether that policy is sufficient without modifying the OS is still UNKNOWN.

### Floating point and segment-boundary evidence

- CONFIRMED: for `soft.c`, `-march=i386 -mno-sse -mno-mmx -msoft-float` still emitted x87 instructions for float and double arithmetic. Adding `-mno-80387` emitted calls to `__addsf3`, `__divdf3` and `__divdi3` in the tested source (`soft-no387.s`). Runtime availability, correctness and calling convention of implementations of these builtins remain unverified. These observations cannot be generalized to all code and flags without further tests.
- CONFIRMED: for a deliberately constructed `R_386_16`, LLD accepted a symbol at `0xfffe` and rejected one at `0x10000` as out of range; see `limit.asm`, the two scripts and `limit-bad.log`. This establishes one static-link overflow check, not the safety of a whole 64 KiB object, stack collision, far pointers, runtime addressing or segment relocations. PLE has no general ELF runtime relocation facility, so absolute segment-dependent addresses cannot simply be presumed valid.

### Reproduction and outstanding work

Run `research/runtime/build.sh` then `timeout 45s research/runtime/qemu.py`. QEMU uses debug I/O port `0xe9` as a test-only reporting channel and QMP to dismiss the splash and enter `test.ple`; it writes screenshots and `debug.log`. Fixed delays make this harness sensitive to slow hosts, and neither a zero QEMU exit status nor an ELF link is a test pass by itself. Compare the debug markers and screen to the source; retain the exact output from each run.

Further required work includes comprehensive register and interrupt tests; confirming the modified CRT/BSS/alignment test at runtime; testing other optimization levels, static and dynamic objects, function pointers and segmented access; verifying allocator ownership and PLE bounds; studying DCR and Rust; independently validating conversion, compiler runtime, complete ABI and architecture alternatives. No stable ABI or final implementation handoff is asserted yet.

## Additional executed tests and provisional architecture

The most recent run (`research/runtime/result-full-O0.log`) produced exactly `PMRSTCyADHEV!` and the test harness reported PASS. The separate earlier O0 and O2 logs both show `PMRSTCyA!`; those runs predate the ESP and full-register tests and use the earlier version of the source. `research/runtime/qemu.py` now asserts the latest marker sequence. `P` means the first C checks passed; `M` covers a local array, a struct passed by pointer, an indirect function call and 64-bit multiplication; `R` tests EAX–EDI, EBP and ESP across `int 23h/AH=00h`; `S` is the earlier EBX test; `T` requires the BIOS tick at `0040:006c` to change during a spin while EBX remains intact; `C` is emitted by the other task; lowercase `y` is **the expected detection of EBX corruption** on an unwrapped yield; `A` is the first limited EBX adapter test; `D` and `H` demonstrate contamination of the high half of ESP by a second task; `E` and `V` demonstrate that `pushad`, yield, `movzx esp,sp`, `popad` restored the tested full-width general registers and ESP after a third task deliberately changed them. `!` is emitted immediately before `retf`; a return to the shell was visually observed in the earlier screenshot. `T` confirms a BIOS tick occurred, not that every possible interrupt path preserves the full machine state. The new startup zeroes `.bss` and aligns the outgoing stack; the current C test observes a zero-initialized global. Since the harness does not poison the initial BSS, this observation alone does not independently prove zeroing on dirty memory.

**PROPOSED MVP direction:** use unmodified Clang/LLVM x86 `-m16`, ELF32-i386 objects, LLD static linking at a segment-relative VMA, a deliberately bounded common CS=DS=SS region, a small CRT and explicit OS-call adapters, and a checked ELF-to-PLE converter. This is now supported by the real execution experiments and is a better initial candidate than a custom LLVM ABI or full protected-mode runtime. It is not yet a safe general-purpose ABI: the app and every transitively called OS path must obey a verified switching/interrupt policy. ESP high-half contamination, reentrant OS handlers, state outside general registers, calls that implicitly yield, foreign resident code, and task interactions remain open. It is **UNKNOWN** whether this policy can deliver a stable ABI without changing x16-PRos; it is also UNKNOWN whether all desired features can avoid LLVM or LLD changes. A protected-mode or unreal-mode extension is a longer-term research candidate only; kernel interoperability and task state cannot be assumed. A true segmented near/far ABI would require substantial compiler, relocation and runtime work, still to be enumerated against the pinned sources.

**PROPOSED experimental boundary contract, not release ABI:** 80386-or-later real mode for the demonstrated 32-bit instructions; DS=SS=CS during C code, 32-bit zero-extended segment-relative data/function pointers and a bounded single-segment address range; 32-bit near calls/returns; preserve the PLE 16-bit far-return frame; align ESP to 16 before a C call; initialize BSS; do not allow stack/image overlap; save complete general registers in assembly adapters, normalize high ESP immediately after returning from a potentially switching syscall and then restore registers. An adapter returning values must capture outputs/flags before restoring state and marshal pointers and errors according to the particular handler. The fixed entry offset 0 in the experiment is not a finished null-pointer policy: the production layout must reserve null and validate every data/function address. ES/FS/GS, direction flag, flags, floating point, varargs, structures, exceptions, full callee-save rules and asynchronous or nested entry remain unspecified pending tests. Compiler version and exact flags are part of the provisional contract, not proof of long-term compatibility.

The linked test contains `R_386_16`, `R_386_32` and `R_386_PC32` records (see `research/runtime/test.relocations.txt`). The raw-binary packer does not inspect or reject unsupported relocation records and is not safe for arbitrary ELF; the next converter experiment must check section layout, symbols, all relocation forms and bounds, ensure BSS/stack capacity, and reject segment-base-dependent values unless represented and applied correctly. No conclusion should be drawn about arbitrary far pointers or link-time optimization from this test.

## DCR integration — initial source inspection

**CONFIRMED (source inspection only):** DCR at the recorded commit has `cc`, `cxx`, `as`, `ar` and `ld` toolchain configuration in `src/core/build_config.rs` (`ToolchainConfig`); `src/utils/build.rs` `resolve_compiler` and `resolve_tool` implement tool/environment selection, and `normalize_target_os` accepts hyphenated targets without proving compiler support. `src/core/build/engine.rs` resolves compiler and linker flags, `ldscript`, a custom output extension and archiver/linker overrides; `src/core/build/builder/artifact.rs` computes custom output names. `prepend_clang_target_flag` detects `clang` in the tool name, which matters for any wrapper name. These are configuration hooks, not proof that DCR can successfully build a PLE, select the correct target libraries or safely cross-compile dependencies. Archive, sysroot, custom-linker invocation, packages and mixed C/NASM compilation still need experiments.

**PROPOSED and untested** future `dcr.toml` sketch, contingent on a real driver that accepts the arguments DCR supplies and performs checked PLE conversion:

```toml
[package]
name = "hello"
version = "0.1.0"
dcr-version = "0.10.1"

[build]
language = "c"
compiler = "pros-clang"
kind = "bin"
extension = "ple"
freestanding = true
cflags = ["-O2"]

[toolchain]
cc = "pros-clang"
ar = "llvm-ar"
```

This is not a working integration claim: the named driver does not exist. Before adopting it, verify DCR's compile/link command lines, target insertion, dependency tooling, archive handling, output names and SDK/sysroot propagation using a test project; avoid host pkg-config and host libraries. DCR is optional and should never be a toolchain dependency.

## Next implementation-research handoff

1. Preserve and run the existing probes first; make QMP waits observe readiness instead of relying on delays. Record version, exact flags, marker sequence, exit code and screenshots per run.
2. Test dirty BSS, stack boundaries and null addresses; verify startup segment and initial register values at runtime. Exercise compiler optimizations on the latest register suite, multiple allocation bases, ELF relocation overflow and unsupported-relocation rejection.
3. Audit every interrupt path and nested scheduler entry, including INT 21h/22h/23h, BIOS calls, task exit/sleep/launch, resident programs, high ESP and FS/GS. Add tests for two or more competing tasks, x87/SSE state and asynchronous IRQs. Revisit whether safe unmodified-OS operation is possible.
4. Check the `-mno-80387` software runtime ABI and link appropriate builtins built for the identical ABI; test numerical results. Then measure C ABI details including structs, variadics, function pointers, 64-bit results and NASM interoperability at multiple optimization levels. Disallow floating point until that evidence exists.
5. Only after these gates, finalize a coherent ABI and the complete requested design, compare alternatives and inspect exact LLVM/LLD change points and DCR integration. Do not promote the test CRT or packer into a production SDK.

### Follow-up: optimized execution and dirty BSS

- CONFIRMED: the latest full register/task suite also passed at `-O2`; `research/runtime/result-full-O2.log` contains `PMRSTCyADHEV!`. This is a separate run of the same selected cases, not a proof for arbitrary optimization or C programs.
- CONFIRMED: `NASM_DEFINES=-DPOISON_BSS research/runtime/build.sh` injects a test-only write of `0xA5` to the linked BSS before the CRT clear. The subsequent QEMU run returned `PMRSTCyADHEV!`, including `P`, which checks the formerly nonzero BSS variable equals zero (`result-poison-O0.log`). This verifies that variable and startup path; multiple sections, nontrivial object lifetimes and malformed linker layouts remain untested.
