# Proposed kernel requirements for a supported LLVM application ABI

Status: PROPOSED; no OS changes implemented. These requirements follow from the pinned OS and the experiments linked in DESIGN.md. They do not promise safety against malicious real-mode applications.

## Preserve existing native interfaces

Do not replace the 16-bit native interrupt frame with PUSHAD in place: the syscall handlers write outputs and CF at fixed offsets (for example `api_sys.asm:135-139,404-420` and `api_fs.asm:382-398`). A changed frame without coordinated changes corrupts these outputs and scheduler entry frames. Existing PLE applications and COM/MZ compatibility must remain regression targets.

Select and document one coherent design before implementation:

1. An extended entry/context mechanism with compatibility adapters for every native interrupt and scheduler continuation; or
2. A separate versioned interface for LLVM tasks with a descriptor identifying the ABI, while explicitly defining transitions into legacy services and back.

A per-task save added only inside `sched_yield` is insufficient if an interrupt or kernel callee already clobbered upper state before reaching the scheduler.

## Context contract

Preserve each task's complete live EAX, EBX, ECX, EDX, ESI, EDI, EBP and ESP across scheduling. Capture state before first clobber and restore it before the resumed continuation can use full-width addresses. Save SS and the appropriate stack-address-size assumptions, CS/IP, DS/ES/FS/GS and the relevant flags. Preserve full-width kernel continuation state as well as application state; blocking keyboard and foreground execution switch from inside a syscall.

The legacy 16-bit IRET frame alone cannot certify all EFLAGS bits. Specify which flags are architectural task state, which are ABI scratch and which are prohibited to user code. Require DF clear at C entry/return, and specify internal handling when saving a non-C context with DF set. Do not mask errors by forcing an arbitrary DF while a suspended kernel continuation expects another value.

For an integer-only MVP, prohibit generated x87/MMX/SSE and define behavior of foreign tasks using them. If admitting hardware floating point, define lazy/eager ownership, exception state and all save/restore paths. Do not emit FXSAVE on the 386 baseline; use an appropriately defined x87 mechanism or raise the minimum CPU. MMX aliases x87 state; SSE requires a separate capability/control-register policy and complete XMM/MXCSR preservation.

## Interrupt and resident policy

Every admitted asynchronous handler must preserve the application's documented full state before changing it, or execute behind a verified trampoline that does. Cover timer, keyboard, mouse, BIOS chains, DOS-installed vectors and optional residents. A trampoline installed after a handler has clobbered state cannot recover the original value. Real mode has no isolation from arbitrary applications rewriting vectors or memory, so a supported-system contract must require cooperative trusted components.

Specify whether an ISR can call native APIs or schedule, and how nesting, scratch storage, stack usage and locking work. Audit the shared caller-segment and scratch variables; a blanket statement that all services are reentrant is unacceptable.

## Foreground waiting and sleep

`sched_dispatch` marks a foreground parent WAITING. `sched_pick_next` must not resume that parent merely because no task is currently READY while a live child is sleeping. Supply a correct idle/wakeup path with interrupts enabled only where the state is consistent. Define what happens when all remaining tasks are waiting, sleeping, paused or dead, including nested foreground children and kernel task 0. Keep terminal input ownership explicit: the shell and foreground task must not silently compete for a queued key.

Regression: reproduce the zero-tick and two-tick `research/switch` variants. The original two-tick combined test produced `CSCFQ` and a shell input character instead of `CSCFQK!`. The exact key consumer/interleaving requires instrumentation; require task-state traces and terminal ownership assertions rather than treating an eventual return from sleep as sufficient.

## Memory API

AH=02 selects free, but its handler passes AX directly to `mem_free`; the segment's high byte conflicts with the function selector. Add a nonconflicting versioned interface or formally revise the parameter convention, for example use BX for the complete segment and move it to AX only after dispatch. Do not select a new function number without checking existing APIs and compatibility. Test blocks at different segment values, double free, unknown segment, exhaustion, descriptor exhaustion, split/coalesce and task exit/kill cleanup. Define whether separately allocated blocks belong to the task and how residency transfers ownership.

A CRT allocator within a pre-reserved application segment can avoid this API in a restricted model; it does not repair global allocation/free semantics.

## Release gates

- Run old PLE, BIN, COM and MZ tests, including their expected interrupt/output conventions.
- Test every switching service with independently compiled programs and nested kernel continuations, plus controlled foreign handlers.
- Test complete GPR/segment/flag preservation, stack limits and the chosen FP policy under both emulators and appropriate hardware.
- Repeat foreground sleep/input tests with no other ready task, several ready tasks, nested children, pause/resume, kill and wakeup.
- Validate memory ownership and cleanup, including failures during load and process creation.
- Keep the PLE-format and loader validation decisions explicit; a converter's checks do not protect the OS from every externally supplied malformed PLE.

None of these requirements authorizes implementation in the original OS during the current research stage.
