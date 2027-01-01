# Experimental C++17 profile

Build the SDK, then explicitly opt in:

```sh
python3 scripts/build-sdk.py
tools/pros-clang++ --pros-experimental-cxx -O2 --pros-save-temps examples/cxx-basic/main.cpp examples/cxx-basic/other.cpp -o build/cxx.ple
```

This wrapper invokes stock Clang with -x c++, C++17, no host includes, no RTTI,
no exceptions or thread-safe statics, integer-only, no sibling-call optimization
and explicit 16-byte outgoing call alignment. Other target restrictions match
C. Header declarations have C linkage where required. Compilation without the
opt-in fails. No STL/libc++ or new/delete implementation is included.

The linker retains sorted .init_array entries. The converter admits only this
specific allocated constructor section and verifies size/alignment, boundary
symbols, every slot's retained relocation and a code-range target. CRT clears
BSS before constructors and calls them before pros_main. Constructor priorities
are checked with independent translation units; automatic destructors are
checked separately. __cxa_atexit stores up to 32 entries in image-owned BSS.
Native return and pros_exit finalize in reverse registration order. Overflow or
invalid registration exits with status -7. There is no dynamic unloading.
Termination from a destructor consumes the current entry before continuing
remaining registrations; this is a bounded freestanding policy, not all hosted
C++ termination behavior.

The target-built registration/finalization helper is deliberately compiled at
O0: an O2 transformation used a relocation before its declared section extent,
which the closed converter rejects. Likewise sibling-call optimization is
explicitly disabled because it produced a PC16 tail relocation. The converter
has not been weakened to admit those unqualified cases.
