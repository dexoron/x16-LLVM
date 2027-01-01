# Restricted Rust no_std/core experiment

Pinned rustc 1.100.1, embedded LLVM 23.1.5, rust-src required. The build uses
unstable custom JSON target and cargo build-std with RUSTC_BOOTSTRAP=1; this is
an explicit experiment, not stable Cargo target support. Context7 documentation
for Rust 1.100.0/custom targets/build-std and pinned local tool probes informed
the setup. Normal Rust std/alloc and arbitrary crates are not supported.

```sh
python3 scripts/build-sdk.py
python3 scripts/build-rust.py examples/rust-no-std/Cargo.toml --opt 2 --output build/librust-example.a
tools/pros-clang --pros-experimental-rust -O2 --pros-save-temps examples/rust-no-std/main.c build/librust-example.a -o build/rust.ple
```

The builder accepts optimization 2/s/z only. An attempted O0 core archive
exceeded the bounded ELF parser's section limit; that mode is rejected rather
than raising parser limits for it. Other modes are not qualified here. Cargo
builds offline; missing cached build-std dependencies are an error. Source and
LLVM checkouts are not modified. Archive members must be real ELF32-i386;
bitcode/host objects are not accepted. The output has a hash/provenance sidecar.
The linking driver requires the Rust opt-in and audits the final linked ISA.
GC selects referenced code; this does not certify every unused core member.

The JSON target disables atomic capabilities, TLS and stack probes. It retains
x87 as required by stock rustc's ABI validation: rustc rejects both disabling
x87 and enabling soft-float in this target. This does NOT admit floating-point
code. The final linked instruction scanner must reject x87/MMX/SSE/post-386
instructions. Inline assembly needed to build upstream core is not disabled
in the target, but arbitrary user assembly is outside the producer contract.

Important ABI distinction: stock Rust on this none/code16 triple emits outgoing
calls with four-byte stack alignment, even when IR DataLayout says S128. Rust
is therefore NOT declared a general implementation of the C ABI-v0 contract.
C can call qualified integer/aggregate Rust exports with 16-byte alignment;
Rust calls into compiled C only through reviewed stack-realignment bridges.
Use pros_rust_exit, pros_rust_write_text and pros_rust_call_i32. The latter
receives a C callback pointer and an i32, aligns before calling that callback.
The tests supply an assembly assertion inside a separately compiled C callback.

The builder checks external references across archive members. Standard memory
references are renamed to pros_rust_memcpy/memmove/memset/memcmp in the generated
objects, then archived with provenance. These bridges realign before invoking
the C runtime. Other unadapted external references fail. This adapts the archive
without changing upstream Rust/core/LLVM sources. Tail calls are disabled;
unneeded CFI metadata from compiler_builtins is discarded by the panic-abort
link profile. Unwinding and exception sections remain unsupported.

The example checks repr(C) aggregate return, integer calls, a core slice over
C-owned storage, a bridged C callback and output. Panic calls the exit bridge
with status 70 and returns to the native supervisor; no panic text/stdio exists.
These are selected core operations, not qualification of all core APIs.

A dynamic copy returning the copied length exercises the redirected memcpy
bridge and checks all destination bytes. A void copy wrapper was also tried;
LLVM lowered that intrinsic to a PC16 tail jump despite disable-tail-calls.
The current converter rejects that lowering. This remains an unsupported input
form; the tested length-returning copy uses an ordinary call. No PC16 support
or whole-core compatibility is claimed.
