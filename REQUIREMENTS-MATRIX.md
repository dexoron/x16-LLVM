> Historical research/planning baseline. SDK implementation is now authorized; current status and evidence: [PROGRESS.md](PROGRESS.md).

# Original TZ requirements matrix

Assessment baseline: [TZ.md](RESEARCH-TZ.md), [DESIGN.md](DESIGN.md), [KERNEL-REQUIREMENTS.md](research/KERNEL-REQUIREMENTS.md) and the documentation-only [implementation handoff](IMPLEMENTATION.md).

This matrix assesses the **research/design assignment**, not the existence of an SDK. No SDK, stable kernel ABI, library port or supported cross-platform release is declared implemented. Existing experiment results below are reported by DESIGN and its linked artifacts; they were not rerun during this handoff. Source dependency HEADs and repository status were inspected. A plan/test specification counts as satisfying a planning requirement only, never an implementation or execution requirement.

Statuses:

- **Fulfilled (выполнено):** the stated research/planning artifact or narrow observation exists; read the scope/evidence column.
- **Partial (частично выполнено):** some evidence or design exists, with material unresolved coverage.
- **Open (открыто):** no adequate confirming research/implementation or acceptance evidence; an explicit exclusion from MVP does not fulfill the long-term requirement.

A/B/C stage IDs refer to IMPLEMENTATION.md. Dependencies are not assertions that those future stages are complete. No row implies general compatibility from a successful example.

## 1. Goals, boundaries and OS research (TZ sections 1–4)

| ID | TZ requirement | Status | Evidence, gap and next owner |
|---|---|---|---|
| T01.1 | LLVM-based native C/C++/Rust/other-language direction | Partial | DESIGN language experiments; A architecture fixed, full runtimes and other languages open (A4/C2). |
| T01.2 | Reuse LLVM and minimize compiler/linker changes | Fulfilled | MVP fixes unmodified 23.1.5 Clang/LLVM/LLD and reused compiler-rt sources; this is a design decision, not a complete SDK. |
| T01.3 | Preserve native API and maximize software compatibility | Partial | Native PLE chosen; broad compatibility unproven; B0/B5 regression gates. |
| T01.4 | Linux/Windows/macOS cross-host use | Open | No qualified clean-host SDK builds; A5. |
| T01.5 | Build-system integration and maintainability | Partial | Driver/integration design and DCR experiment; no supported integration, A5. |
| T02.1 | Work in x16-LLVM; original OS read-only | Fulfilled | Research is under SDK; original OS working tree clean at handoff inspection. Future B explicitly separate. |
| T03.1 | Research only; no full SDK/backend/libc/linker implementation | Fulfilled | This task added planning documents only; existing experiments remain research inputs. |
| T04.1 | Actual minimum OS CPU versus LLVM-app CPU | Partial | MVP 386 requirement established; OS-wide minimum not proved by boot CPU directive. A0/B0. |
| T04.2 | Modes, 32-bit registers/operands/addressing | Fulfilled | DESIGN code16 execution/source evidence; bounded examples, not scheduler safety. |
| T04.3 | FPU availability and state policy | Partial | Soft-runtime/foreign-state tests; actual broad hardware policy/qualification open (B1/B2). |
| T04.4 | A20, unreal/protected-mode mechanisms | Partial | XMS source paths identified; persistent runtime/firmware behavior open (C0/C1). |
| T04.5 | Physical memory/allocator organization | Partial | Paragraph heap/descriptor and byte-request limits recorded; full ownership/fragmentation/cleanup audit open (B4). |
| T04.6 | CS/DS/ES/SS/FS/GS behavior | Partial | Loader/scheduler and selected extended-state probes; complete path audit open (A0/B1/B2). |
| T04.7 | Code/data/stack/static/dynamic object limits and memory diagram | Partial | A common-segment layout/budget fixed; worst-case stacks and loader arena accounting still need tests (A1/A2). |
| T04.8 | Multiple segments, near/far/huge pointers | Partial | Near-offset MVP explicitly bounded; general far/huge semantics not implemented or completely designed (C0/C2). |
| T04.9 | Allocation ownership, residency and task transitions | Open | Important source details/cleanup rules unresolved; B4. |
| T04.10 | PLE header, offsets, endian, table and entry/stack | Fulfilled | DESIGN records v1 fields and loader/ple.inc references; A1 must turn them into checked format tests. |
| T04.11 | PLE loading, registers, arguments, exit and allocation | Partial | Loader entry and native return observed; complete argument lifetime, ownership and failure validation open (A1/A2/B5). |
| T04.12 | ELF32-to-PLE feasibility without loader modification | Partial | Restricted image executed at two bases; arbitrary input/relocations not proved (A1). |
| T04.13 | COM, MZ and BIN alternatives/compatibility | Partial | Native paths identified, not a complete loader/ABI study; B0/B5. |
| T04.14 | Syscalls: text output, version and termination | Partial | Source examples/tested calls in DESIGN; final per-service clobber and error matrix incomplete (A0/A3). |
| T04.15 | Input/filesystem/time/graphics register and error contracts | Partial | Some source mappings/snapshots, no exhaustive service/branch coverage; A3. Graphics deferred pending audit. |
| T04.16 | System allocate/free behavior | Partial | AH/AX free conflict confirmed; correct versioned API and ownership open (B4). A arena avoids, does not repair it. |
| T04.17 | Scheduling/full 32-bit and FP state/reentrancy | Partial | Corruption and limited wrapper restoration demonstrated; system-wide safety absent (B1/B2). |
| T04.18 | Full native/BIOS/resident/nested interrupt audit | Open | DESIGN explicitly says incomplete; A0 and B0/B2 mandatory before broad support. |

## 2. LLVM investigation and required experiments (TZ section 5)

| ID | TZ requirement | Status | Evidence, gap and next owner |
|---|---|---|---|
| T05.1 | Pin compiler/LLD/source versions and compare | Fulfilled | DESIGN revisions and installed versions; dependency HEADs match at handoff. Future executable recheck in A0. |
| T05.2 | x86 -m16, code16/code16gcc, triple/DataLayout | Fulfilled | DESIGN records actual IR/layout/disassembly and source points; not a native 16-bit-pointer ABI. |
| T05.3 | MC/assembler/address spaces/calling conventions | Partial | Some lowering/MC source points identified; general segment/address-space semantics open (A0/C2). |
| T05.4 | ELF32, scripts, LLD/archives/LTO and cross compilation | Partial | Small link/ABI experiments; full producer and host contract not qualified (A1/A5). |
| T05.5 | compiler-rt/freestanding closure | Partial | Selected unmodified helpers executed; complete required dependency closure, numerical and ISA coverage open (A2). |
| E01 | Simple arithmetic | Fulfilled | Narrow integer research cases executed; no exhaustive compiler correctness claim. A0 regression input. |
| E02 | Function calls | Fulfilled | C/C-NASM research cases executed; A0 external-ABI suite still needed. |
| E03 | Argument passing | Partial | Integer and selected aggregate examples; widths/alignments/optimizations incomplete (A0). |
| E04 | Return values | Partial | Integer and selected sret cases including retl $4; complete type matrix open (A0). |
| E05 | Stack behavior | Partial | Startup/call and contaminated ESP cases; bounds, all continuations and overflow not proved (A2/B1). |
| E06 | Local variables | Fulfilled | Executed ABI programs use local data; scoped observation only. |
| E07 | Global variables | Fulfilled | Placement/data tests observed initialized globals for tested images. |
| E08 | Static variables | Partial | Linked static storage cases exist; systematic lifetime/initialization and C++ static guards open (A0/A4). |
| E09 | Pointers | Partial | Near-offset cases observed; bounds/provenance and arbitrary pointer arithmetic not guaranteed (A0/A1). |
| E10 | Arrays | Fulfilled | Tested memory/ABI and Rust slice cases; no arbitrary-size or cross-segment claim. |
| E11 | Structures | Partial | Selected layout and cross-NASM sret fixtures; all aggregate/packing/bitfield cases open (A0). |
| E12 | Function pointers | Partial | Selected ABI cases; general callbacks/optimizations/relocation coverage open (A0/A1). |
| E13 | 32/64-bit arithmetic | Partial | Selected signed/unsigned helpers and quotient/remainder executed; boundaries/randomized closure open (A2). |
| E14 | Floating point | Partial | Selected software operations and edge cases, no complete FP ABI/fenv/rounding guarantee (A2/A4). |
| E15 | C calls NASM | Fulfilled | Narrow scalar and selected sret interoperability observed. |
| E16 | NASM calls C | Fulfilled | Narrow scalar/preserved-register and selected sret observations. |
| E17 | Beyond 64 KiB | Fulfilled | Boundary experiment performed: QEMU discrepancy and Bochs faults documented; it establishes a limitation, not support. |
| E18 | Multiple segments | Partial | Placement/native segment/state probes; general multi-segment C access and far calls unsupported (C). |
| E19 | Syscalls with generated code | Partial | Selected snapshots/wrappers, not every service or firmware (A3). |
| E20 | Generated code during task switches | Partial | Controlled yield and some switching paths; two-tick combined failure and asynchronous corruption remain blockers (B1–B3). |
| T05.6 | Reproducible experiments, expected/observed results, reasons for unavailable tests | Partial | Extensive research sources/logs, but fixed delays, hardware gaps and incomplete coverage remain. A0 harness. |

## 3. Alternatives, ABI and toolchain (TZ sections 6–8)

| ID | TZ requirement | Status | Evidence, gap and next owner |
|---|---|---|---|
| T06.A | Existing LLVM -m16 option | Fulfilled | Chosen for MVP with CPU/ABI/segment/runtime limits and execution evidence; no blanket compatibility. |
| T06.B | Specialized x86 segmented ABI, concrete component impact | Partial | DESIGN investigation files/functions listed; exact pointer/relocation semantics and patch scope UNKNOWN (C2). |
| T06.C | 32-bit protected/unreal environment | Partial | Candidate risks/bridges identified; transition/scheduler/runtime feasibility not established (C0/C1). |
| T06.D | Watcom, GCC IA-16, DJGPP, DOS/32A, FreeDOS comparison | Partial | Watcom/DJGPP references; other primary-source studies incomplete (C0). |
| T06.1 | Full complexity/performance/portability/maintenance comparison | Partial | Qualitative alternatives table; quantitative costs/performance/workload comparison missing (C0). |
| T06.2 | MVP and long-term architectural recommendation | Fulfilled | Single-segment stock LLVM fixed; protected-mode investigation recommended conditionally, not a validated final runtime. |
| T07.1 | CPU/mode/triple/layout/type sizes and alignments | Partial | Concrete baseline specified; complete fundamental/enum/packing/overalignment probes remain (A0). |
| T07.2 | Pointer/address-space/aggregate representation | Partial | Bounded 32-bit offsets and some aggregates; all aggregate/bitfield rules not covered (A0/C2). |
| T07.3 | Stack, argument/return/sret, variadics, function pointers | Partial | Proposed observed ABI includes sret cleanup exception; full independent conformance open (A0). |
| T07.4 | Caller/callee/segment/flag preservation | Partial | C boundary subset specified; OS/interrupt preservation blockers remain (B1/B2). |
| T07.5 | Cross-language/NASM ABI | Partial | Selected integer and aggregate cases, no complete C++/Rust ABI or FP interoperability (A0/A4). |
| T07.6 | Syscall ABI adapters/errors | Partial | Adapter contract and initial service scope planned; per-service execution qualification open (A3). |
| T07.7 | Data/BSS/startup/exit/dynamic memory/runtime | Partial | Proposed concrete CRT/arena interfaces; implementation and full loader contract open (A1/A2/B4/B5). |
| T07.8 | Machine-code examples and stack schemes | Partial | DESIGN links actual disassembly; final CRT-private offsets/all boundary frames still to freeze (A0/A2). |
| T08.1 | Complete source-to-native pipeline | Fulfilled | LLVM IR/ELF objects/LLD/checked converter/PLE architecture fixed in handoff. Planning claim only. |
| T08.2 | Reuse/adapt/new component classification | Fulfilled | IMPLEMENTATION section 3 specifies stock compiler/linker/runtime sources versus owned components and exclusions. |
| T08.3 | libc alternatives rather than unjustified full rewrite | Partial | Minimal freestanding primitives planned; comparative libc footprint/licensing study open before broader adoption (A2/A5). |
| T08.4 | Driver CLI/sysroot/headers/archives/CRT interfaces | Fulfilled | Concrete CLI, files, manifest and target-runtime contracts in handoff; SDK not implemented. |
| T08.5 | libc++/libc++abi/Rust core/alloc/std decisions | Fulfilled | Component scope explicitly classified: optional core experiment, others excluded/later; no support claimed. |

## 4. Languages, ports, tests and roadmap (TZ sections 9–13)

| ID | TZ requirement | Status | Evidence, gap and next owner |
|---|---|---|---|
| T09.C | C standard, library/builtins/files/heap limits | Partial | C11 freestanding integer baseline and runtime plan; complete compiler/library conformance and API coverage open (A0–A3). |
| T09.CXX | C++ constructors/destructors/new/delete/RTTI/exceptions/STL | Partial | One restricted constructor/local destructor run; excluded features not fulfilled long-term; A4 and later runtime projects. |
| T09.R1 | Existing rustc/custom target/codegen/C ABI/core | Partial | Narrow no_std/core integer experiment executed; core-wide ABI/codegen/ISA verification open (A4). |
| T09.R2 | Rust alloc/std/global allocator/panic/builtins/atomics | Partial | Panic/builtin strategy and restrictions planned; atomics unqualified, alloc/std not available (A4/C2). |
| T09.O | Other LLVM languages' frontend/runtime conditions | Partial | LLVM compatibility alone explicitly insufficient; individual frontend/runtime feasibility remains unresearched. |
| T10.1 | Small C/mathematical libraries, zlib, miniz, Lua, SQLite | Partial | Obstacles and rough budgets discussed; no measured port/footprint or complete math-library review (A5/C0). |
| T10.2 | Small C++ apps and no_std crates | Partial | Restricted examples exist, real dependency/library ports unqualified (A4/A5). |
| T10.3 | Make/CMake/Meson/Ninja/Cargo integration requirements | Fulfilled | Isolation/target-probe/driver requirements and future files defined; no integration implementation implied. |
| T10.4 | Future DCR integration requirements | Partial | Configuration/source inspection and wrapper execution; target/dependency/archive/mixed-assembly isolation open (A5). |
| T11.1 | Unit/codegen/ABI/relocation/format/integration test design | Fulfilled | Concrete stage-specific test obligations and result harness in IMPLEMENTATION. Tests are planned, not all executed. |
| T11.2 | Actual guest results, syscalls and multitasking testing | Partial | Research results and known failures; complete acceptance suite not present (A0–A5/B). |
| T11.3 | Segment-boundary/corrupt-file/native-compatibility coverage | Partial | Boundary and selected malformed ELF tests exist; broad malformed PLE/native format regressions open (A1/B5). |
| T11.4 | Automated result collection and deadlines | Partial | Research runners/logs exist; robust readiness/return detection and unified CI pending (A0). |
| T12.1 | Ordered roadmap with files/components/interfaces/dependencies | Fulfilled | IMPLEMENTATION A0–A5, B0–B5, C0–C2 supplies each field and cross-stream graph. |
| T12.2 | Ready criteria, tests, limits and kernel blockers per stage | Fulfilled | Explicit per-stage gates; maintained support depends on B, extended memory remains independent. |
| T13.1 | CONFIRMED/INFERRED/PROPOSED/UNKNOWN/BLOCKER distinction | Fulfilled | DESIGN labels evidence; this handoff marks all new implementation artifacts future work. |
| T13.2 | Source symbols/lines, external sources, commands and observed results | Partial | DESIGN has many precise links; complete service/mode/ownership audits and some comparisons remain absent. |
| T13.3 | Record OS/DCR/LLVM commits; disclose fundamental limits | Fulfilled | Pinned commits and blockers explicitly retained; no SDK compatibility guarantees inferred. |

## 5. Output structure: all 28 requested DESIGN topics (TZ section 14)

DESIGN is organized into combined thematic sections rather than the literal 28-heading outline. This table maps every requested topic; it does not pretend that the original document has been rewritten or that partial topics became complete by adding a handoff.

| ID | Required topic | Status | Location / remaining gap |
|---|---|---|---|
| D01 | Executive Summary | Fulfilled | DESIGN executive summary. |
| D02 | Research Environment | Fulfilled | DESIGN environment/evidence and pinned commits. |
| D03 | x16-PRos Architecture | Partial | DESIGN CPU/memory/context/API; full native audit pending. |
| D04 | CPU Requirements | Partial | MVP 386 fixed; complete OS baseline/physical qualification open. |
| D05 | Memory Model | Partial | DESIGN + IMPLEMENTATION invariants; ownership and full loader allocation audit open. |
| D06 | Executable Formats | Partial | Detailed PLE; COM/MZ/BIN research incomplete. |
| D07 | System Call Interface | Partial | DESIGN examples; complete per-service matrix missing. |
| D08 | LLVM Capabilities | Partial | Extensive tested subset; generalized segmented features unproven. |
| D09 | Experimental Results | Fulfilled | DESIGN linked sources/logs with limitations and failures. |
| D10 | Architectural Alternatives | Partial | Comparisons present; IA-16/DOS32A/FreeDOS and quantitative evaluation open. |
| D11 | Selected Architecture | Fulfilled | DESIGN direction fixed by IMPLEMENTATION section 3. |
| D12 | ABI Specification | Partial | Concrete proposed subset, not frozen or fully qualified. |
| D13 | Toolchain Architecture | Fulfilled | IMPLEMENTATION component flow/ownership/interfaces. |
| D14 | Linking and Relocations | Partial | Restricted strategy and A1 detailed contract task; semantic validation still open. |
| D15 | Runtime Architecture | Partial | CRT/arena/adapters/builtins plan; implementations and full continuation policy open. |
| D16 | C Support | Partial | Observed subset and defined MVP, no general C SDK. |
| D17 | C++ Support | Partial | Restricted experiment; A4 gate. |
| D18 | Rust Support | Partial | Restricted experiment; A4 gate. |
| D19 | Third-Party Software Compatibility | Partial | Obstacles documented; no qualified ports or measurements. |
| D20 | Proposed Repository Structure | Fulfilled | IMPLEMENTATION per-stage paths and ownership. |
| D21 | Testing Strategy | Fulfilled | IMPLEMENTATION per-stage tests/harness and release gates. |
| D22 | Implementation Roadmap | Fulfilled | IMPLEMENTATION dependency graph and staged execution. |
| D23 | Known Limitations | Fulfilled | DESIGN support classification and explicit handoff limits. |
| D24 | Risks and Blockers | Fulfilled | DESIGN blockers, kernel requirements, each handoff stage. |
| D25 | Open Questions | Fulfilled | Unknowns explicitly enumerated by topic/stage; answers remain open. |
| D26 | Acceptance Criteria | Fulfilled | IMPLEMENTATION differentiates A acceptance and B maintained release gates. |
| D27 | Implementation Handoff | Fulfilled | IMPLEMENTATION instructions, file list, order, interfaces and evidence policy. |
| D28 | References | Fulfilled | DESIGN external/local references and handoff input links; full missing comparisons still need research. |

## 6. Research completion and appended repository/linker requirements

| ID | TZ requirement | Status | Evidence, gap and next owner |
|---|---|---|---|
| T15.1 | Overall original research acceptance | Partial | Many feasibility findings confirmed; exhaustive ABI/syscall/ownership/format/compatibility research remains open. This task completes planning handoff, not all original research. |
| T15.2 | Source OS unchanged; inspect repository status | Fulfilled | OS, DCR and LLVM source worktrees clean at inspection. SDK already had staged submodule setup and untracked research/DESIGN; preserved. |
| T15.3 | No commit/push or full implementation after research | Fulfilled | Documentation-only handoff; no commit/push performed. |
| X.DCR.1 | Inspect architecture, toolchain overrides, flags and output formats | Partial | DESIGN source references and successful wrapper experiment; all flag/config semantics not qualified. |
| X.DCR.2 | Cross-target identity/sysroot/dependencies/static archives | Open | Host-triple paths in prototype; full target isolation and dependency behavior untested (A5). |
| X.DCR.3 | No source changes, optional integration, example and commit | Fulfilled | DCR clean, pinned commit and future TOML in DESIGN; optional A5 adapter contract. |
| X.LLVM.1 | Read-only submodule, no unnecessary full rebuild | Fulfilled | Source revision recorded; no compiler/source build or edits during this handoff. |
| X.LLVM.2 | Concrete modification impact if needed | Partial | Investigation points/functions documented; exact extended ABI patch/test scope unresolved pending C0/C2. No MVP fork required by decision. |
| X.LINK.1 | Stock LLD scripts + external checked converter | Partial | Restricted prototype executed; production checking contract not implemented (A1). |
| X.LINK.2 | Retain and interpret relocations, VMA/LMA and bounds | Partial | Selected relocations and overflow observations; completeness/addends/symbol semantics and producer provenance open (A1). |
| X.LINK.3 | Native PLE LLD writer versus specialized linker | Partial | Not selected for MVP; detailed feasibility/cost comparison and full change plan remain open if C2 requires them. |
| X.LINK.4 | GNU ld and mold alternatives | Partial | Small archive/script link tests; no guest-qualified general compatibility. Not mandatory MVP dependencies. |
| X.LINK.5 | Static archives, LTO/ThinLTO, GC, near/far relocation semantics | Partial | Selected archives/LTO cases; general combinations and extended pointer models unqualified (A1/A5/C2). |
| X.LINK.6 | Correctness-first, no new linker during research | Fulfilled | Unmodified LLD fixed; reject unproven cases, no replacement implementation. |

## 7. Blocking register and exit conditions

| Blocker | Current state | Blocks | Closure owner/evidence |
|---|---|---|---|
| BK01 Complete IRQ/BIOS/resident/context contract | Open | Maintained ABI and unqualified original-OS safety | B0–B2 audit + full-state continuation/interrupt tests |
| BK02 Foreground sleep/input interleaving | Open, failed combined research case | Supported foreground sleep/input | B3 traced state/ownership regression |
| BK03 System free selector/segment conflict and ownership | Confirmed defect, no repair | General external allocation/free API | B4 versioned contract + cleanup/exhaustion tests |
| BK04 Converter semantic/format coverage | Research prototype only | Accepted A PLE production pipeline | A1 closed producer contract, adversarial fixtures, independent PLE validation |
| BK05 Complete ABI/builtin/ISA qualification | Partial evidence | Frozen supported C ABI and language upgrades | A0/A2/A4 independent external-object tests and final binary checks |
| BK06 Loader/native regressions and physical targets | Incomplete | Kernel release and hardware support claims | B5 format/cleanup regressions and declared target qualification |
| BK07 Extended address model | Unselected/unproved | Extended-memory applications, broad alloc/ports | C0–C2 and coordinated B extensions |

Closing BK01–BK06 does not fulfill BK07. Conversely an extended-memory demo cannot close the stable-kernel, compiler/runtime or converter gates. All support claims must name exact OS/toolchain/profile/host/firmware/CPU and tested feature set.
