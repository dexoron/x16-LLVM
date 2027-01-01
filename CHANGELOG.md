# Changelog

## v0.2.0-experimental

- Bounded private arena and initial C allocation/abort functions.
- Opt-in C++17 constructors, reverse destruction and explicit destructor capacity.
- Restricted Rust no_std/core builder, target-built ELF archives and alignment bridges.
- Checked heap boundaries and initializer pointers, language/error-path regressions.
- Per-language Russian usage guide with setup, builds, execution and explicit supported/unsupported features.
- 16 host tests and 50 recorded guest outcomes match expectations on QEMU/Bochs.
- No complete STL/Rust alloc/std or stable kernel ABI claim.

## v0.1.0-experimental

First working freestanding integer C milestone for the original x16-PRos.

- Unmodified Clang/LLD 23.1.5, ELF32-i386, checked PLE v1 conversion.
- Native CRT, bounded argument copy, BSS initialization and native return.
- Minimal memory functions, source-built integer compiler-rt, text and version API.
- Strict standalone driver with compile modes, object provenance and saved evidence.
- Explicit 16-byte call alignment, C/NASM ABI and independent numerical tests.
- QEMU and Bochs i386 execution at six optimization levels and two load bases;
  negative-result/timeout detection and Bochs segment-limit regression.
- Planning/research sources and pinned LLVM submodule included in repository.

Experimental limitations: one common 64 KiB segment, 80386 minimum, integer C,
no private heap yet, no general libc, files/blocking/scheduling API, C++/Rust
qualification, cross-host packaging or physical-hardware qualification. Complete
A0–A5 gates and stable asynchronous/kernel ABI remain open. See PROGRESS.md.
