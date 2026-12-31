> Historical research/planning baseline. SDK implementation is now authorized; current status and evidence: [PROGRESS.md](PROGRESS.md).

# x16-LLVM implementation handoff

Status: final planning baseline; implementation NOT started or authorized by this document.
Language: English, following [TZ.md](RESEARCH-TZ.md). All paths below are relative to `x16-LLVM/` unless explicitly prefixed with another repository name. Listed source files are future deliverables, not existing implementations.

## 1. Decision and scope

Build an **experimental single-segment SDK for the original x16-PRos** first. Develop the kernel contract separately. A **maintained SDK** is a later release of the SDK against a versioned, implemented and validated kernel ABI, with a documented support envelope. Memory expansion is a third, independent research direction; it is neither an MVP dependency nor a prerequisite for a maintained, bounded single-segment SDK.

The three workstreams have independent backlogs and acceptance gates:

| Workstream | Product and ownership | May proceed independently | Must not claim |
|---|---|---|---|
| A — experimental SDK | `x16-LLVM`; unmodified original OS; restricted C runtime and opt-in C++/Rust experiments | Host tools, converter, CRT, ABI tests, audited native adapters, packaging | General scheduling/IRQ safety, a stable OS ABI, arbitrary ELF or source compatibility |
| B — kernel ABI | Separately authorized OS development; specification and compatibility tests initially live here | ABI decision, entry/context audit, scheduler and memory contract design | That an SDK wrapper repairs asynchronous corruption or that a context save alone fixes all handlers |
| C — extended memory | Separate experiments and ADRs, later separately versioned runtime/ABI | Requirements, candidate comparison and bounded prototypes after authorization | That current XMS copying provides a persistent flat application environment |

**Maintained SDK gate = accepted A implementation + accepted B contract/implementation + release qualification.** This is a support/release milestone spanning A and B, not a fourth development workstream. C remains optional. A can be published only with an experimental label and enumerated environment assumptions; successful A tests cannot satisfy B implicitly.

The present task changes documentation only. Do not start implementation, modify LLVM, DCR or x16-PRos, commit, or push. A subsequent developer needs a new implementation task before creating the future files listed here. This handoff does not override the original repositories' read-only rules.

## 2. Inputs, evidence and reproducibility

Read [DESIGN.md](DESIGN.md), [kernel requirements](research/KERNEL-REQUIREMENTS.md), [requirements matrix](REQUIREMENTS-MATRIX.md) and [original assignment](RESEARCH-TZ.md) before implementation. This document fixes scope and sequencing; DESIGN remains the evidence inventory, and kernel requirements remain the detailed B acceptance constraints. Unresolved research is not promoted to confirmed behavior.

The inspected dependency HEADs match the DESIGN baseline:

| Dependency | Pinned baseline |
|---|---|
| LLVM/Clang/LLD/compiler-rt | 23.1.5, llvm-project `392dfff97d29b59d77e5cac6d4b6ef2585fe7117` |
| Original x16-PRos | `61f3902e5c4f64377a7341e7f865bb331eb15490` |
| Optional DCR | 0.10.1, `004ea1a0c15a6f04b5bde8c5e2f4f0e6991dcdcc` |
| Rust research | rustc 1.100.1, embedded LLVM 23.1.5, as recorded in DESIGN; recheck executable and rust-src before use |

NASM 3.02, QEMU 11.1.3 and Bochs 3.1 are research versions, not a host compatibility guarantee. Capture actual executable paths, versions, hashes, source revisions, flags, firmware, CPU model and image configuration in every future test run. Keep output under ignored `build/` and `test-results/`; do not overwrite historical `research/` evidence.

Evidence already recorded, not rerun by this documentation task:

- Selected integer ABI/compiler-rt tests, C/NASM interoperability, a restricted C++ constructor/local destructor and integer Rust/C calls executed in the original OS.
- The same converter-generated image ran at CS `0x420f` and `0x3105`. This proves placement for that image only.
- A deliberately injected asynchronous handler corrupted upper EBX. This proves wrappers cannot provide an unconditional IRQ guarantee; it does not establish that the stock BIOS behaves identically.
- Zero-tick combined switching passed; the two-tick variant did not finish and showed shell input interference. Exact interleaving still requires instrumentation.
- The system free selector conflicts with the segment parameter. The research converter and DCR wrapper are incomplete prototypes.
- QEMU accepted an out-of-segment access in the documented case; Bochs i386/486 boundary tests faulted. QEMU-only execution cannot certify segment bounds. Physical 386 validation remains open.

## 3. Fixed MVP architecture

| Component | Required decision |
|---|---|
| Compiler | Unmodified LLVM/Clang **23.1.5**, existing x86 backend with `-m16`; no fork or custom backend |
| Linker | Unmodified **LLD 23.1.5**, static ELF link with an SDK linker script and retained relocations |
| Intermediate format | Little-endian **ELF32-i386**; relocatable objects followed by a restricted ET_EXEC |
| CPU/mode | **80386 minimum**, ordinary 16-bit real mode with 32-bit operands/address overrides; no required FPU/MMX/SSE |
| Address model | **CS=DS=SS**, one common 64 KiB segment; 32-bit near offsets with a restricted valid range, not 16-bit C pointers |
| Startup | Own CRT and assembly syscall adapters; preserve native loader/return conventions |
| Compiler runtime | Curated **compiler-rt** builtins built from unmodified pinned sources for this target; never reuse host machine-code archives |
| Output | **Checking ELF-to-PLE converter**, native PLE v1; no raw objcopy/pack-only release path |
| Primary language | **Freestanding C**, initially integer subset; C11 baseline, C17 conformance only for tested freestanding features |
| Optional languages | Experimental C++ without exceptions/RTTI/STL, experimental Rust `no_std`; separate opt-in gates |
| Build integration | Standalone driver; **DCR optional**, no dependency from SDK build/runtime to DCR |

### ABI and memory invariants

Use the observed `i386-unknown-none-code16` effective triple and DataLayout:

```text
e-m:e-p:32:32-p270:32:32-p271:32:32-p272:64:64-i128:128-f64:32:64-f80:32-n8:16:32-S128
```

A0 must record the exact driver invocation that produces it and reject drift. `-m16` emits code for 16-bit mode while retaining a 32-bit C ABI. Do not change DataLayout to obtain near/far pointers. Clang fundamental layout and sret/varargs evidence are in DESIGN; expand these probes before calling the external ABI frozen. Bytes are 8 bits; char/_Bool 1-byte size/alignment, short 2/2, int/long/pointers 4/4, long long and double 8/4, float 4/4, long double 12/4, wchar_t 4/4. Long-double representation does not grant arithmetic support. Bitfields, packing, enums, over-alignment and all aggregates require additional conformance fixtures.

Compiled code uses downward-growing, zero-extended ESP, 16-byte alignment immediately before a call, 32-bit near call/return addresses; EAX/ECX/EDX are scratch, EBX/ESI/EDI/EBP preserved; integer returns use EAX or EDX:EAX. Audit hidden structure-result cleanup: the tested three-int structure uses `retl $4`, so generic caller-only cleanup is incorrect. C/NASM and Rust `extern "C"` boundaries must independently pass conformance. DF must be clear at C entry/return. ES must be set when a primitive needs it; do not assume the loader's ES equals CS. FS/GS are not a general application storage facility in A.

Freeze this initial layout for A (all intervals are half-open offsets into the common segment):

```text
[0x0000,0x0010) reserved, including NULL
[0x0010,image_end) CRT, text, rodata, data, constructor arrays, materialized BSS
[align_up(image_end,16),heap_end) optional bounded private arena
[heap_end,0xE000) reserved collision margin/canary if configured
[0xE000,0x10000) stack reservation, native return frame and CRT save area
```

Require `image_end <= heap_end <= 0xE000`. A full 8 KiB is NOT available to C: subtract the native return frame, CRT saves and alignment. The loader's initial SP is `0xfffe`, then `0xfffa` after its far-return frame; CRT must retain the exact native SS:SP/return context and restore it for `retf`. Do not place a return address across the segment boundary or initialize ESP to `0x10000`. Define all CRT-private stack offsets in A2 before use. The 8 KiB reservation is a budget, not evidence that recursion or interrupts fit. There is no hardware guard page or null protection. Static bounds checks cannot prove arbitrary C pointer/stack safety.

One-past pointers may be represented for comparison but never dereferenced; SDK adapters must check `offset`, `length` and `length <= limit-offset` before narrowing to 16 bits. Allocations, buffers and instruction operands must never wrap or cross `0xffff`; a full 65536-byte ordinary object cannot fit with this layout. Additional system segments are not ordinary C heap storage. General far/huge pointers, segment-spanning arrays and direct physical addresses are out of A.

### Component flow and public interfaces

```text
C / opt-in C++ / opt-in Rust -> pinned frontend -> ELF32 .o / .a
  -> pros-clang driver -> LLD + crt0 + libpros + libpros-mini + compiler-rt
  -> program.elf + program.map + link manifest
  -> pros-elf2ple (validate first) -> program.ple + validation report
  -> disposable original-OS image -> guest test harness
```

The SDK owns drivers, linker script, CRT, headers, native adapters, minimal memory/string functions, a private-arena allocator, manifests and converter. LLVM/Clang/LLD/llvm-ar and compiler-rt source are reused without edits. Do not ship a full libc, libc++/libc++abi, Rust `alloc`/`std` or a custom linker in MVP. Compare minimal libc alternatives for size/licensing before adopting one later; compiler-rt does not provide the OS API or an entire libc.

Proposed CLI contract (to implement and test in A5):

- `pros-clang -c input.c -o input.o`: compile only, no CRT/converter; support `-E`, `-S` and dependency-file modes separately.
- `pros-clang objects... libraries... -o app.ple`: closed SDK link pipeline; preserve optional ELF/map/report with `--pros-save-temps`.
- `pros-clang --pros-profile=experimental-original --pros-environment=environment.json ...`: explicit original-OS profile. Environment file records audited handlers, firmware and service set; a self-declaration is not certification.
- `pros-clang --pros-print-config`: machine-readable tool versions, effective target, sysroot, flags and profile; no target execution.
- `pros-elf2ple --elf app.elf --manifest app.link.json --output app.ple --report app.validation.json`: exit 0 only after all checks; nonzero leaves no new final PLE; structured error codes and readable diagnostics.
- `pros-clang++` requires experimental C++ opt-in. Cargo invokes a separately documented Rust linker adapter; do not pretend the C driver compiles Rust source.

Unknown/unsupported flags, mixed host/target objects, unsupported ISA, missing builtins, dynamic linking, TLS, exceptions, PIC/PIE and unqualified LTO fail explicitly. Never silently discard flags as the research DCR wrapper does. The driver must prevent implicit host includes/libraries and validate archives as well as direct objects. A caller bypassing the producer contract is outside the converter's semantic guarantee.

## 4. Workstream A — experimental SDK implementation stages

### A0 — baseline, contracts and reliable test harness

**Files:** `toolchain/versions.json`, `profiles/experimental-original.json`, `docs/abi-v0.md`, `docs/environment-contract.md`, `docs/syscalls-v0.csv`, `tests/harness/run_guest.py`, `tests/harness/result.schema.json`, `tests/fixtures/native/`, `tests/abi/`, `tests/isa/`, `tests/test_baseline.py`.

**Architecture/interfaces:** version manifest pins dependency identities; profile separates target/ISA from environment restrictions. Harness takes image, CPU, firmware, program and deadline and emits JSON with actual values, completion, native return and logs. Syscall rows identify INT/AH, source symbol/lines, input/output, CF/error, clobbers, pointer span, scheduling, nesting and approval status. Probe real runtime readiness rather than sleeping a fixed boot delay. Use disposable disk copies.

**Dependencies/order:** first A stage; reuse research fixtures as inputs only after reading them. Define exact integer-only flags from the pinned compiler probes, including disabling x87 as well as SSE/MMX, no host runtime, PIC/PIE, stack protector or unexpected unwind/TLS support. Audit final machine code, including every runtime member actually linked. A compiler option alone is insufficient proof of ISA compliance.

**Ready/tests:** executable versions and target layout match baseline; independently compiled scalar/aggregate/varargs/C-NASM fixtures run with value checks, callee-saved sentinels and return-to-native-caller evidence. Test O0/O1/O2/O3/Os/Oz; LTO/ThinLTO stay opt-in pending dedicated passes. Harness distinguishes timeout, guest fault, missing marker, incorrect result and native return failure; known failure fixtures must fail. Bochs i386 boundary fixture checks `0xffff` versus `0x10000`; QEMU remains a faster complementary runner. Tests include negative CPU/ISA and host-contamination cases.

**Limits/kernel blockers:** approve only audited service/environment combinations. No B change blocks host infrastructure; unknown IRQ/BIOS preservation blocks a broad guest safety claim. Record unsupported environments, do not disable interrupts for the whole application as a substitute for an ABI.

### A1 — ELF/PLE contract, linker layout and checking converter

**Files:** `docs/elf-ple-contract-v0.md`, `schemas/link-manifest-v0.json`, `schemas/conversion-report-v0.json`, `ld/pros-single.ld`, `tools/pros_elf2ple/{__main__,elf,validate,relocations,ple}.py`, `tests/converter/`, `tests/fixtures/elf/`, `tests/fixtures/ple/`, `tests/fuzz/converter_fuzz.py`.

**Architecture/interfaces:** separate bounded binary parsing, semantic validation and output encoding. Begin with a narrow allowlist of ELF32 ET_EXEC sections, program headers, symbols and relocation uses. Add `.init_array` only with A4. Reject unknown allocated sections, `.got.plt` until audited, TLS, dynamic headers, undefined symbols, unsupported absolute/segment addresses, far pointers and relocation forms. PLE v1 layout follows DESIGN and `features/ple/ple.asm`/`programs/PLE/ple.inc`; entry/stack IDs are 0, table/payload offsets paragraph aligned, payload size fits u16, entry is executable, SP uses the agreed CRT convention. Validate PLE independently after encoding.

Use LLD with retained relocations and an explicit script. Define VMA=LMA segment-relative placement and correspondence between every loadable section and program header, including alignment, permissions policy and NOBITS. Materialize BSS bytes in the PLE payload and also allow CRT zeroing of the declared BSS range; test their agreement. Check rounded **whole PLE** size and the loader's stack-derived arena allocation, not just 64 KiB payload: headers/table also consume arena memory. Detect overflow/truncation before writing any output. W^X metadata policy is an input restriction, not real-mode memory protection.

The manifest records all object/archive member hashes, effective target/flags, linker script identity, output hash and defined relocation roles. Generate it in the controlled driver; validate the inputs before linking. Retained relocations alone do not prove complete coverage, and a manifest is not proof of arbitrary machine-code intent. Specify which raw constants are allowed (for example integer literals) and disallow unsupported inline assembly/far addresses or require explicit reviewed adapter metadata. R_386_16/R_386_32/R_386_PC32 are candidates, not an unconditional whitelist: define allowed symbol classes, signed/unsigned addends, field width, S+A/P semantics and intended use before admitting each. Reject R_386_PC16 initially. An empty relocation table can be valid only under a separately proven input case; counting one record cannot prove completeness. If provenance/semantics cannot be established, reject that input class rather than weakening checks.

**Dependencies/order:** after A0 contract, before executing new CRT images; independent parser tests need no guest. Research `pack.py` and converter are references, not production components.

**Ready/tests:** acceptance means correctness for the documented closed producer/input contract, not arbitrary ELF verification. Fixtures cover null/entry, BSS, alignment, gaps, file/section/program-header mismatches, VMA/LMA, symbols/addends, archive selection, relocation coverage, overflow, one-past values, section overlap, heap/stack collision, truncated tables/strings, oversized counts and malicious inputs. Property/fuzz tests enforce bounded resource use and deterministic rejection without output. Guest relocation/global/function-pointer tests run at at least two allocated bases in QEMU and Bochs; changed entry/data/relocation fixtures must fail. Have an independently written PLE parser check output against the documented bytes. External ELF lacking the contract must be rejected.

**Limits/kernel blockers:** no B dependency for host conversion. Guest loader allocation/cleanup audit is needed for A's admission rules; B5 blocks claiming that the kernel safely handles arbitrary malformed external PLE files. The converter cannot prove general pointer correctness or prevent arbitrary real-mode code from escaping its model.

### A2 — CRT and initial integer freestanding runtime

**Files:** `runtime/crt/crt0.asm`, `runtime/crt/exit.asm`, `runtime/crt/layout.inc`, `runtime/minic/{memcpy,memmove,memset,memcmp,strlen}.c`, `runtime/arena/arena.c`, `include/pros/{startup,arena}.h`, `include/{stddef,stdint,stdbool,limits,string}.h`, `runtime/compiler-rt/builtins.list`, `runtime/compiler-rt/build.py`, `tests/crt/`, `tests/runtime/`, `tests/abi/layout.c`.

**Architecture/interfaces:** native entry -> save loader return/argument context -> establish CS=DS=SS and clean full ESP/DF -> zero BSS -> invoke C entry with a bounded copied argument representation -> restore native context -> return. Define `int pros_main(const char *args)` and bounded argument-copy/error policy; do not invent `argc/argv` or assume original DS/ES/SI already form a C pointer. `pros_exit(int status)` is nonreturning; distinguish native exit capabilities from a test result channel, since a C status is not automatically an OS exit code.

Implement memory primitives without recursively generating their own builtin calls. Compiler-rt archive contains only enumerated target-built helpers and recursive dependencies. Arena API is `pros_arena_alloc(size, alignment)` / `pros_arena_free(ptr)` with explicit exhaustion/invalid-pointer policy; it owns only `[heap_begin,heap_end)` and never calls broken system free. Do not expose a hosted malloc contract before alignment, free/reuse and error behavior are tested.

**Dependencies/order:** A0+A1; implement CRT and memory primitives before builtins that depend on them, then integer helper closure, then arena. Use startup/link symbols validated by the converter, not duplicate magic bounds.

**Ready/tests:** nonzero prefilled BSS becomes zero; data/constants survive; empty/long arguments bounded; repeated launch/return preserves native stack and caller state; worst permitted initial stack layout is checked. Memory tests cover zero, boundaries, overlaps, return pointers, aliasing and optimizer recursion; division/remainder tests cover boundary and pseudorandom defined inputs against an independent host reference, including 64-bit helpers. Arena tests cover alignment, exhaustion, reuse and invalid frees. Report code/data/BSS/heap/stack reservation per executable. Test no FPU/MMX/SSE or post-386 instructions in the final supported path.

**Limits/kernel blockers:** no OS-wide allocation/free used; recursion and dynamic stack use remain application responsibilities. Full arbitrary preemption safety still blocked by B1/B2; bounded stack canaries detect some corruption after the fact and cannot guarantee prevention. Integer C is the default. FP soft runtime has separate experimental tests; no long-double/fenv guarantee.

### A3 — audited native service adapters

**Files:** `runtime/libpros/{output,system,input,files,time}.asm`, `include/pros/{api,errors,output,input,files,time}.h`, `docs/syscalls-v0.csv` updates, `tests/syscalls/`, `tests/scheduling/`, `tests/interrupts/`.

**Architecture/interfaces:** per-service assembly marshalling, never direct compiler-generated INT calls. Public functions use C near offsets and fixed-width types; define SDK-local `pros_status` and CF/native-error mappings without inventing OS errno behavior. Initial approved API is bounded text output, version query and termination; blocking input/files/time are added only after their rows are audited. `pros_write_text(const char *text, uint32_t length)` validates the full span and supplies the native NUL-terminated form via bounded scratch if needed. Avoid a shared global scratch buffer across nested/switching calls. Unsupported APIs return an explicit SDK unsupported status or are absent from this profile, never a false success.

Save required full-width state at the boundary, capture results/CF before restoration, restore and normalize ESP only according to the proven frame. Prove kernel continuation behavior for every admitted switching path; do not copy the prototype pushad/popad sequence blindly. No wrapper can repair a clobber that happened in an asynchronous handler while ordinary code was running.

**Dependencies/order:** A0 audit+A2 CRT/runtime. Add nonblocking services first, then files/time with precise bounds/ownership, then opt-in yield/input/launch/sleep tests. Graphics remains out until a separate per-function audit exists. No global memory allocation/free binding in A.

**Ready/tests:** independently compiled C callers check actual outputs/errors, full preserved registers, DF and segments; both successful and failing native calls tested. Inject trusted test handlers on disposable images to detect forbidden clobbers. Reproduce zero- and two-tick switch variants; failing/unknown cases remain marked unsupported with stored traces. File tests include buffer bounds, zero/maximum lengths and errors, and must not run against user data. Multi-task tests measure continuation state rather than a marker alone.

**Limits/kernel blockers:** B1/B2 block unrestricted asynchronous/nested/switching safety; B3 blocks supported foreground sleep/input semantics; B4 blocks a general system-heap API. MVP can ship a smaller API with those omissions, but must list them in its profile and release notes. Do not label it a complete libpros or libc.

### A4 — opt-in C++ and Rust no_std experiments

**Files:** `runtime/cxx/{init,terminate}.cpp`, `include/pros/cxx.h`, `targets/rust/x16-pros-experimental.json`, `runtime/rust/{Cargo.toml,src/lib.rs}`, `examples/{cxx-basic,rust-no-std}/`, `tests/{cxx,rust,interop}/`, `docs/{cxx-experimental,rust-experimental}.md`.

**Architecture/interfaces:** C++ constructor iteration uses admitted `.init_array`; automatic destructors are tested. Either implement bounded global destructor registration with explicit capacity/ordering or reject programs needing it; do not silently drop destructors. Exceptions, RTTI, TLS, thread-safe statics, libc++, new/delete and global dynamic allocation remain excluded initially. Termination follows the CRT exit contract.

Rust uses pinned rustc/rust-src and a custom target validated against emitted code/layout, `core` and enumerated compiler builtins, panic-abort handler and integer-only `extern "C"` exports. Rust internal ABI is not the public ABI. No `alloc`/`std`/global allocator in A; remove unvalidated atomic capability claims, and test that unsupported atomic configurations fail rather than assume 32-bit atomics are safe on a 386. Do not fake rustc's rejected no-x87/soft-float configuration; if stock rustc cannot satisfy this profile, narrow to demonstrated integer cases or mark that feature blocked. Build-std/bootstrap instability is an experimental toolchain constraint.

**Dependencies/order:** A0–A3 integer path; separate language gates do not block C MVP. Constructor section support depends on A1 extension tests. Rust FP, exceptions and unwinding are not required deliverables.

**Ready/tests:** multi-translation-unit constructors, ordering, automatic destructors, termination failures and unsupported-feature rejection; Rust/C/NASM integer callbacks, aggregate/layout probes, slice ownership/bounds and panic termination with actual guest values. Check linked ISA, helper closure and stack/memory budgets. Repeat conformance per optimization and every admitted LTO mode. Treat unavailable/failed Rust tests as blocked, never skipped-success.

**Limits/kernel blockers:** inherits A's context/handler restrictions; B completion alone does not establish C++ library or Rust runtime compatibility. Custom target compilation and successful core construction are insufficient acceptance.

### A5 — standalone driver, sysroot, packaging and optional integrations

**Files:** `tools/{pros-clang,pros-clang++,pros-rust-link}`, `tools/driver/`, `scripts/{build-sdk,check-sdk,package-sdk}.py`, `sysroot/manifest.json`, `cmake/pros-experimental.cmake`, `meson/pros-experimental.ini`, `examples/{hello-c,make,ninja}/`, `integrations/dcr/{README.md,dcr.toml}`, `integrations/cargo/config.toml`, `tests/driver/`, `tests/integration/`, `docs/{installation,support-policy,porting}.md`, `CHANGELOG.md`.

**Architecture/interfaces:** implement CLI from section 3; sysroot packages target headers, crt0, libpros, minimal runtime, target compiler-rt and script. No host search-path leakage. Archives stay ELF, final executable is PLE; LTO support is gated per exact toolchain/profile. Record licenses/source hashes of all redistributed components. Prototype the Python host tooling first on Linux; qualify Windows and macOS separately, including paths, subprocesses and packaging. Do not call them supported because the compiler is cross-platform.

DCR integration consumes the standalone driver and llvm-ar through existing configuration, without DCR source changes. Keep actual target identity, per-target build directories and sysroot isolation explicit; the recorded host-triple wrapper experiment is not a native DCR target implementation. If DCR cannot honor the contract, document a blocker and omit integration; never discard incompatible flags. Make/Ninja adapters are direct invocations; CMake/Meson prevent execution of target probes and host dependency discovery. Cargo adapter depends on A4.

**Dependencies/order:** stage driver skeleton early for A1 manifests, but release assembly follows A1–A3; A4 and each integration qualify independently. DCR is never a mandatory SDK build/test dependency.

**Ready/tests:** clean install/build of hello and a static-library example, compile-only/preprocess/assembly/dependency/response-file paths, errors for host objects/unknown flags, archive extraction and dead-section GC, hermetic include/library search. Guest results checked in QEMU+Bochs for each admitted integration. DCR test includes mixed C/NASM, `.a`, output extension, transitive target dependencies and concurrent host/target builds; failure keeps it experimental/unavailable. Each host gets a clean installation test before support is listed. Port only measured small libraries first; record code/static/peak heap/stack budget and compare defined results to a reference. zlib/miniz/Lua/SQLite have no presumed fit or porting guarantee.

**Limits/kernel blockers:** A can release only as experimental-original with explicit omissions and known failures. B1–B5 block promotion to maintained. No supported host, language, library or build-system claim without its qualification record.

## 5. Workstream B — stable kernel ABI

B changes require separate authorization in an isolated OS checkout; the original checkout remains read-only in this handoff. Proposed OS file names below are relative to that future checkout. Exact implementation paths may change after the B0 ADR, but the listed semantic obligations must remain. These changes do not require a new LLVM backend.

### B0 — versioned ABI and compatibility design

**Files:** here: `docs/kernel/abi-v1.md`, `docs/kernel/entry-audit.csv`, `docs/adr/0001-kernel-abi.md`, `tests/kernel/legacy/`; proposed OS additions: `docs/llvm-abi-v1.md`, `src/kernel/features/llvm_abi.inc`.

**Architecture/interfaces:** choose one coherent design from KERNEL-REQUIREMENTS: extended entry/context with legacy adapters, or a separately versioned LLVM task interface/descriptor and explicit transitions to legacy services. Specify task identity/capability query, field offsets/size/version, flags, entry/exit, stack address size, errors, service reentrancy, IRQ/resident trust policy and memory ownership. Do not assign new INT/AH numbers until auditing collisions. PLE metadata/descriptor negotiation must retain old applications; no heuristic detection from instruction bytes.

**Dependencies/order:** no A or C completion needed; audit every syscall/IRQ/BIOS chain and scheduler continuation first. Decide contract before changing frames. Existing 16-bit output/CF offsets must remain valid or be adapted coherently.

**Ready/tests:** approved contract covers all switching entries, nested continuations and legacy adapters; tests enumerate every required path and known failure. ABI descriptor layout/negotiation tests reject unsupported versions. Baseline PLE/BIN/COM/MZ fixtures preserve old outputs/register conventions. Unresolved rows are release blockers, not implied-preserved state.

**Limits/blockers:** cannot claim protection against malicious real-mode tasks or untrusted IVT writers. No maintained SDK until B1–B5 acceptance; B0 is specification only.

### B1 — full-width task and kernel continuation context

**Files:** proposed OS: `src/kernel/features/llvm_context.asm`, updates to `features/sched.asm`, API entry modules and shared frame definitions; here: `tests/kernel/context/`, `tests/kernel/flags/`.

**Architecture/interfaces:** capture EAX–EDI/EBP/full ESP, SS, CS/IP, DS/ES/FS/GS and specified flags before first destructive operation; restore before any continuation uses full-width values. Version the context structure from B0. Include kernel continuations suspended inside blocking input/foreground calls. Define DF behavior and high EFLAGS state/scratch/prohibited bits. Integer-only ABI prohibits generated x87/MMX/SSE and defines foreign-task policy; hardware FP is a separate capability with appropriate per-task save/restore, never unconditional FXSAVE on a 386.

**Dependencies/order:** B0; implement entry capture, task representation, all save/restore paths and legacy adapters together. Simply replacing PUSHA with PUSHAD in place is forbidden because handlers patch fixed frame slots.

**Ready/tests:** sentinels in every full-width register/segment and specified flags survive yield/sleep/input/foreground/background/exit/kill and nested continuation switches; stress multiple tasks and stack alignment. Legacy interrupt outputs and CF unchanged. Foreign FP users handled according to the declared policy; no unsupported baseline ISA emitted.

**Limits/blockers:** B2 must also preserve state in asynchronous handlers; saving only in sched_yield cannot recover state already destroyed. Hardware-specific qualification remains necessary.

### B2 — asynchronous handlers and reentrancy

**Files:** proposed OS updates to timer/keyboard/mouse/BIOS-chain/resident entry wrappers and API scratch handling as identified by B0; here: `docs/kernel/handler-policy.md`, `tests/kernel/interrupts/`, `tests/kernel/reentrancy/`.

**Architecture/interfaces:** audited entry trampoline saves full required state before handler clobbers; contract defines permitted nesting, scheduling, stack usage, IF/DF and service calls. Remove shared per-call scratch or make it task-local/protected with a documented non-reentrancy rule. Audit optional XMS, DOS vector installation and BIOS chains; unsupported residents cannot join the supported environment automatically.

**Dependencies/order:** B0 and B1 frame contract; asynchronous audit may proceed alongside B1 implementation. Define lock/idle behavior before enabling nested scheduling.

**Ready/tests:** interrupt injection at ordinary compiled instruction boundaries, during adapters and nested kernel calls; verify all preserved state and CF/output mappings, timeouts for deadlock, stack budgets, multiple firmware configurations. A deliberately nonconforming handler must invalidate the environment qualification, not be reported contained. Test real intended peripherals/firmware before hardware support claims.

**Limits/blockers:** trusted cooperative system only. No software trampoline installed after a destructive handler can reconstruct the original register values. External firmware that fails the contract blocks that firmware configuration.

### B3 — foreground wait, idle/wakeup and input ownership

**Files:** proposed updates to `src/kernel/features/sched.asm` and terminal/input ownership sites found by B0; here: `tests/kernel/foreground/`, `tests/kernel/task-trace.schema.json`.

**Architecture/interfaces:** scheduler must not resume a WAITING parent while a live child sleeps; add a consistent interruptible idle/wakeup path when nothing is READY. Define all-waiting/sleeping/paused/dead behavior, task 0 fallback, nested foreground children and terminal key ownership. Export test-only task-state traces without changing public legacy service semantics.

**Dependencies/order:** B0; integrate against B1/B2 context/locking contracts. Instrument original failure first, then fix state transitions; do not infer the precise consumer from existing screen output alone.

**Ready/tests:** original zero/two-tick repro completes with exact expected results and native parent return; traces prove WAITING parent exclusion and single terminal input owner. Test no other ready task, several ready tasks, nested children, pause/resume, kill, wakeup and all-blocked cases with deadlines.

**Limits/blockers:** B3 fixes scheduler semantics; it does not establish full-width context correctness by itself. A foreground sleep/input API cannot be promoted while B3 is open.

### B4 — memory free, allocation ownership and cleanup

**Files:** proposed updates to `src/kernel/features/api/api_sys.asm`, `src/kernel/features/memory.asm`, task cleanup paths and versioned API definitions; here: `docs/kernel/memory-api-v1.md`, `tests/kernel/memory/`.

**Architecture/interfaces:** choose a nonconflicting parameter location (e.g. complete segment in BX, copied to AX after dispatch) under B0's audited versioned selector. Preserve existing interfaces or explicitly document legacy broken behavior rather than silently reinterpret it. Specify paragraphs/bytes, maximum block, descriptors, error returns, owner, transfer/residency, process-exit/kill/load-failure cleanup and invalid-free rules. Separate external segment handles from ordinary C offsets.

**Dependencies/order:** B0; audit ownership/cleanup before exposing an SDK system allocator. B1/B2 needed for supported API execution; C is not required.

**Ready/tests:** blocks with different segment high bytes allocate/free correctly; zero/maximum/oversized requests, exhaustion, descriptor exhaustion, split/coalesce, unknown/double free, exit/kill and failed load leave consistent ownership/accounting. SDK near arena regression remains independent.

**Limits/blockers:** fixing free does not make multiple segments a flat malloc heap or permit huge pointers. No claim of arbitrary ownership isolation in real mode.

### B5 — loader/legacy validation and maintained SDK qualification

**Files:** here: `docs/kernel/loader-contract.md`, `docs/support-matrix.md`, `tests/kernel/loader/`, `tests/qualification/`, `releases/qualification.schema.json`; proposed OS changes only where loader validation/cleanup audit requires them, including `src/kernel/features/ple/ple.asm`.

**Architecture/interfaces:** negotiate ABI version/capabilities and explicit compatible OS versions. Define loader validation of file length, table counts/ranges, segment IDs, entry/SP, allocation arithmetic and failure cleanup. Retain legacy format behavior; distinguish converter input rejection from kernel loader acceptance of external files. Supported profile uses B capabilities; original-OS profile remains experimental and separate.

**Dependencies/order:** A0–A3+A5 and all B0–B4 mandatory; A4 languages independently qualified. B5 can design loader tests early. Requires separately authorized kernel changes and physical target access for hardware qualification.

**Ready/tests:** entire context/IRQ/foreground/memory/loader and native PLE/BIN/COM/MZ suite passes on declared emulator/firmware/host combinations and any claimed hardware. Malformed files fail without leaks/corruption on disposable images. Clean SDK installations and independently compiled ABI clients pass. Publish exact support matrix, reproducible qualification results, known limits, ABI/runtime versioning, regression CI, maintainer/release procedure and compatibility policy. No unowned open blocker can be waived by changing its label.

**Limits/blockers:** maintained means supported within this tested cooperative-system envelope, not arbitrary software, firmware or hostile handler compatibility. If hardware is unavailable, physical hardware support remains explicitly unqualified. A supported single-segment SDK still has all documented memory limits; language libraries require their own gates.

## 6. Workstream C — extended memory, independent of MVP

### C0 — measure and select a memory model

**Files:** `docs/memory/requirements.md`, `docs/memory/comparison.md`, `docs/adr/0002-extended-memory.md`, `tests/memory-model/budgets/`.

**Architecture/interfaces:** compare (1) explicit segment-handle/copy APIs retaining near C, (2) true near/far/huge compiler ABI, (3) protected-mode 32-bit runtime with native/BIOS bridge, and (4) persistent unreal-mode runtime with segment-cache invalidation rules. Prefer investigating protected mode as the long-term candidate from DESIGN, not as an already proven choice. Measure candidate library code/heap/stack/object needs; determine isolation, A20, CPU, segment reload, ownership and switching requirements.

**Dependencies/order:** no A release or B implementation needed for research. Use A measurements when available; alternative compiler/extender primary-source study remains required (IA-16, Watcom, DJGPP, DOS/32A, FreeDOS). Pin all references/tools and separate demonstrated properties from estimates.

**Ready/tests:** ADR selects or rejects a candidate against measured workloads, CPU/porting costs, maintenance, kernel changes and fallback. Automated budget reports reproduce numbers and expose oversized objects. No larger-memory success inferred from QEMU's segment-limit omission.

**Limits/kernel blockers:** mode-switch/A20/IRQ ownership and memory allocation must be specified before execution prototypes. C does not silently raise A's CPU baseline.

### C1 — isolated runtime/bridge proof

**Files:** after separate authorization: `research/extended-memory/{README.md,run.py,bridge.asm,probes/}`, `docs/memory/bridge-abi.md`, `tests/memory-model/{a20,transitions,interrupts,ownership}/`.

**Architecture/interfaces:** prototype only the selected C0 model in a disposable OS copy. Define bridge entry/exit register/segment/flag/stack state, pointer/buffer translation, copy bounds, error handling, BIOS/native calls and exceptional/failed transitions. Assign a new ABI/profile; never pass a flat pointer directly to a legacy segmented API. Do not treat XMS copy code as a ready execution runtime.

**Dependencies/order:** C0 ADR; coordinate with B context, resident/A20 and ownership specifications; actual extended task scheduling is blocked until those mechanisms support the chosen model.

**Ready/tests:** verify mode/A20 state and physical addresses before/after each transition; memory alias/wrap tests, interrupts inside transitions, failed service calls, repeated switches and task exit restore native environment. QEMU+Bochs and suitable hardware required for claims beyond emulation. Compare legacy application regressions.

**Limits/kernel blockers:** a single boot/demo is not a multitasking runtime. Persistent hidden segment limits, descriptor state, fault paths and firmware behavior remain release blockers until specified/tested.

### C2 — optional compiler/format changes and future SDK

**Files:** `docs/memory/compiler-impact.md`, `docs/abi-extended.md`, `docs/memory/format-v2.md`, `tests/{codegen-extended,relocations-extended,abi-extended}/`, later isolated patch sets under `patches/extended-abi/` only after a separately approved fork decision.

**Architecture/interfaces:** if a flat protected-mode design can reuse stock LLVM/LLD, keep them unchanged and concentrate on runtime/kernel/loader. If a true segmented ABI is chosen, specify pointer representations/conversions/arithmetic, near/far calls, DataLayout, Rust/C frontends, object relocations and loader fixups together. Investigation points from DESIGN: Clang `Basic/Targets/X86.h`, `CodeGen/Targets/X86.cpp`; LLVM `TargetParser/TargetDataLayout.cpp`, X86 target machine/calling-convention/lowering, MC code emitter/ELF writer; LLD `ELF/Arch/X86.cpp`, writer/output integration. These are investigation points, not a complete approved patch plan. Native PLE output from LLD and a custom linker remain alternatives needing cost/benefit evidence, not MVP deliverables.

**Dependencies/order:** C0+C1 evidence plus kernel support for selected model; exact fork size/scope remains UNKNOWN. Produce per-file/function change and test plan before any LLVM edit. Stable A/B ABI remains versioned and regression tested.

**Ready/tests:** cross-language conformance, pointer boundary/normalization, near/far calls, assembler encodings, relocation overflow/addends, loader transitions, failure cleanup, LTO/archive semantics and legacy compatibility all pass for the new model. Compiler upgrade and patch-maintenance burden documented. Rust alloc, larger libc/C++ libraries and ports are separate runtime projects after address/ownership/ABI acceptance; std/exceptions are not automatic consequences of more memory.

**Limits/kernel blockers:** cannot release before chosen B extensions, loader/format and context policy are implemented/qualified. Neither true segmented nor protected-mode compatibility is promised by this handoff.

## 7. Execution order, acceptance and next developer checklist

```text
A0 -> A1 -> A2 -> A3 -> A5 -> experimental-original release
                   \-> A4 -> optional language qualification
B0 -> B1/B2 + B3 + B4 -> B5 + accepted A -> maintained single-segment SDK
C0 -> C1 -> C2 -> separately versioned extended SDK, if justified
```

A5's manifest/driver scaffolding is needed during A1, but packaging/integrations wait for A acceptance. B can proceed alongside A after authorization; C0 can proceed independently. B is a release dependency for maintained support, not a reason to block all A host work. No stage is complete merely because files exist or the compiler exits successfully.

On the next implementation assignment:

1. Re-read task authorization and repository instructions; snapshot `git status` in SDK, OS, DCR and LLVM submodule. Preserve pre-existing staged/untracked work. Do not reset or commit another contributor's changes.
2. Recheck pinned revisions/executables and research reproducers. Read source before reusing a prototype. Record drift and stop the affected feature if its assumptions no longer hold.
3. Implement A0 first, with a minimal auditable admitted environment/service list. Track each requirement by its matrix ID. Treat documented known failures as failures/unsupported features, not passing tests.
4. Implement one stage at a time; update feature status and evidence with commands, expected/observed values, artifacts and limitations. Blocked optional languages/integrations do not block an honestly restricted C MVP.
5. Never repair original OS, DCR or LLVM in the course of A. Kernel work needs its own authorized isolated checkout and B gates. Do not silently relax the fixed architecture to pass a test.
6. Deliver reviewable source, reproducible test command, results, size budgets and updated support matrix. Keep release/publication/commit/push governed by the active user task; this document authorizes none of them.

Current completion statement: **architecture split and handoff documented; SDK, kernel ABI and extended-memory implementation remain future work**. The original research assignment is only partially satisfied as detailed in the matrix; this planning document does not erase its open audits, compatibility research or hardware gaps.

## 8. References and documentation handling

- [DESIGN](DESIGN.md): local source/evidence references, individual research commands and logs; [ABI tests](research/abi/README.md).
- [Kernel requirements](research/KERNEL-REQUIREMENTS.md): native frame compatibility, full context, handlers, foreground wait, memory and release obligations.
- [Original TZ](RESEARCH-TZ.md) and [requirement status matrix](REQUIREMENTS-MATRIX.md).
- [Clang X86 documentation](https://github.com/llvm/llvm-project/blob/llvmorg-23.1.5/clang/docs/UsersManual.md): version-pinned documentation source. Context7 was queried for LLVM/Clang -m16 and freestanding behavior during planning; its returned main-branch summary confirms code16 output generally but does not validate this pinned ABI or guest behavior. Use pinned local source and probes for release decisions.

Future library/CLI API changes must use Context7 as required by the task instructions, and then reconcile fetched documentation with pinned sources. No external documentation summary replaces actual guest conformance tests.
