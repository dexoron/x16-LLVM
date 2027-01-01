# x16-LLVM experimental SDK

Current experimental tag: **v0.2.0-experimental**. See [CHANGELOG.md](CHANGELOG.md).

**[Инструкция на русском: C, C++, Rust — сборка, запуск, что работает и что нет](docs/usage-ru.md).**

Freestanding **integer C SDK**, with opt-in C++17 and restricted Rust no_std/core experiments
for the original x16-PRos. Unmodified
Clang/LLD 23.1.5, x86 `-m16`, ELF32-i386, checked PLE v1, one common 64 KiB
CS/DS/SS segment, 80386 minimum. This is not a stable kernel ABI or hosted libc.

On Linux, install Python 3, Clang/LLD/llvm-ar 23.1.5, NASM and GNU objdump.
The LLVM sources at `third_party/llvm-project` must be pinned to
`392dfff97d29b59d77e5cac6d4b6ef2585fe7117` for compiler-rt. Initialize the pinned submodule after cloning:

```sh
git submodule update --init --depth 1 third_party/llvm-project
python3 scripts/build-sdk.py
tools/pros-clang -O2 examples/hello-c/main.c -o build/hello.ple
```

Copy `hello.ple` to the OS disk and launch it by name in the x16-PRos shell.
Programs define `int pros_main(const char *args)` and can call
`pros_write_text(text,length)`. No host include/library search is used.

```c
#include <pros/output.h>
int pros_main(const char *args) {
    (void)args;
    return pros_write_text("Hello!\r\n", 8);
}
```

Separate compilation: `tools/pros-clang -O2 -c main.c -o main.o`, then
`tools/pros-clang main.o -o main.ple`; retain `main.o.pros.json` beside the object.
`-E`, `-S`, `-MMD -MF file`, `@response-file` and `--pros-print-config` are
implemented. Use `--pros-save-temps` to retain ELF/map/disassembly/input evidence
and link manifest. A validation report is always written. Unsupported flags,
host objects, inline assembly, float, TLS, PIC and LTO fail explicitly.

Testing requires a built original OS at `../x16-PRos`, QEMU and mtools:

```sh
python3 scripts/build-sdk.py --test-poison-bss
python3 -m unittest discover -s tests -p test_sdk.py -v
python3 tests/run_abi.py
python3 tests/harness/run_guest.py build/hello.ple --output test-results/hello-qemu
# Existing research Bochs built for i386, if available:
python3 tests/run_abi.py --emulator bochs --bochs research/bochs/build386/bochs
# Run all implemented gates and leave a normal SDK + build/hello.ple:
python3 scripts/check-sdk.py --bochs research/bochs/build386/bochs
```

Guest images/logs/manifests are under ignored `test-results/`; the harness never
edits OS sources or its disk. It configures a disposable copy for unattended
boot and requires actual result **and native return**, twice at distinct bases.
See [PROGRESS.md](PROGRESS.md), [ABI](docs/abi-v0.md),
[producer contract](docs/elf-ple-contract-v0.md) and
[environment restrictions](docs/environment-contract.md).

A bounded private heap and initial C allocation functions are available. Files,
blocking input, switching services, full libc/STL and Rust alloc/std remain
unimplemented. See [standard runtime](docs/standard-runtime.md),
[C++](docs/cxx-experimental.md) and [Rust](docs/rust-experimental.md).
compiler-rt is built from unmodified LLVM sources; its Apache-2.0 with LLVM
Exceptions license is in `third_party/llvm-project/compiler-rt/LICENSE.TXT`.
Do not substitute a host compiler-rt archive. Windows/macOS hosts and physical
hardware remain unqualified. Full asynchronous register preservation requires
the separately scoped kernel work; wrappers cannot guarantee it.

## License

x16-LLVM is licensed under [Apache-2.0 WITH LLVM-exception](LICENSE).
Third-party components retain their respective licenses and notices, including
the LLVM submodule and compiler-rt.

## Experimental language builds

```sh
python3 scripts/build-sdk.py
tools/pros-clang++ --pros-experimental-cxx -O2 examples/cxx-basic/main.cpp examples/cxx-basic/other.cpp -o build/cxx.ple
python3 scripts/build-rust.py examples/rust-no-std/Cargo.toml --opt 2 --output build/librust-example.a
tools/pros-clang --pros-experimental-rust -O2 examples/rust-no-std/main.c build/librust-example.a -o build/rust.ple
```

Rust requires pinned rustc 1.100.1/rust-src and unstable bootstrap. It uses
explicit stack-alignment bridges for Rust→C; direct unadapted external calls
are rejected. This is a restricted no_std/core experiment, not general Rust
ABI or std support. C++ has no exceptions, RTTI, STL or new/delete runtime.

Additional test commands:

```sh
python3 tests/run_extended.py
python3 tests/run_extended.py --languages rust --opts 2 s z
python3 tests/run_language_failures.py
python3 tests/check_rust_rejections.py
# Repeat guest suites with --emulator bochs --bochs research/bochs/build386/bochs
```
