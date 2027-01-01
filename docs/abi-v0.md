# Experimental integer ABI v0

This is workstream A on the original OS, not a stable kernel ABI. CPU baseline:
80386 real mode, ordinary 64 KiB segment, CS=DS=SS. LLVM 23.1.5 `-m16` uses
32-bit near offsets, 32-bit CALL/RET and i386 C layout; pointers are not 16-bit.
The exact triple/DataLayout is pinned in `toolchain/versions.json` and checked
by `python3 -m unittest discover -s tests`.

- EAX/ECX/EDX scratch; EBX/ESI/EDI/EBP preserved. DF clear at C boundaries.
- ESP is a zero-extended segment offset; 16-byte alignment immediately before CALL.
  The producer explicitly uses `-mstack-alignment=16`: with the other integer
  flags alone, an independently checked O2 call used four-byte alignment even
  though LLVM IR still reported S128. The six-level C/NASM sentinel regression
  detects this mismatch; it must not be removed or relaxed.
- Integers through 32 bits return EAX; 64 bits use EDX:EAX.
- A tested three-int structure uses a hidden result pointer and `retl $4`.
  Other aggregate classes are not comprehensively qualified.
- Scalars: char/bool 1/1, short 2/2, int/long/pointer 4/4, long long 8/4.
  Long-double **storage** is 12/4, without floating arithmetic support.
- Offsets `[0,16)` reserved; image starts at 16, image end <= `0xe000`.
  `[0xe000,0x10000)` is a stack budget, not a guard page. No heap yet.

Native SP after loader IRET is `0xfffa` (far return frame at fffa..fffd).
CRT first zero-extends ESP, then saves EFLAGS (4), PUSHAD (32), DS/ES/FS/GS
(8). Saved frame begins at `0xffce`. Aligning down gives `0xffc0`; the
16-byte outgoing argument area begins at `0xffb0`, and CALL puts its return
address at `0xffac`. Interrupt usage, adapters and C frames consume additional
space. The canary occupies e000..e003; it detects some corruption after execution,
cannot prevent overflow or certify a worst-case stack. Entry saves the exact
frame pointer and restores segments/GPRs/EFLAGS before native RETF.

`int pros_main(const char *args)` receives a private copy from loader ES:SI
(kernel segment, not DS:SI). At most 255 characters plus NUL; longer strings
return debug status -3 without calling C. BSS is explicitly zeroed; tests can
prefill it with A5 immediately before clearing (`--test-poison-bss` SDK build).
`pros_exit(status)` restores the same native context from any C call depth.
The OS does not expose this status to its shell; `~XXXXXXXX~` on port e9 is
test evidence only. `^XXXX^` identifies the loaded CS. Neither marker proves
native return: the independent native AUTOEXEC supervisor emits @A@/@D@ after
the respective foreground calls complete and checks its SP.

No x87/MMX/SSE, TLS, PIC, LTO, threads, C++ or Rust in this initial driver.
Source AST checks reject floating/atomic types, inline assembly and non-null
integer-to-pointer conversions. ISA scanning decodes code16, rejecting
unlisted mnemonics. F3 BSF (displayed as TZCNT) is admitted for Clang's nonzero
ctz use: i386 executes BSF; BMI hardware executes TZCNT with the same nonzero
result. This is exercised by target-built compiler-rt division under Bochs
i386. The scan is not a control-flow or memory-safety proof. Computed pointers,
recursion, unsafe C and arbitrary interrupt handlers still require care.

## A2/A4 extensions and Rust boundary

The static image/BSS end is aligned to 16. The private allocator owns
[__heap_begin=image_end,__heap_end=dff0); dff0..e000 remains a margin. Native
entry frame offsets and C 16-byte outgoing alignment are unchanged.

C++ uses this C/code16 ABI with exceptions/RTTI/thread-safe statics disabled.
Constructor pointers are called with aligned ESP after BSS clear. Normal return
and pros_exit run reverse registered destruction before restoring the loader.

Stock Rust's none/code16 outbound calls align only to four bytes. Its selected
integer/aggregate exports accept the stricter C caller alignment; outbound C
calls MUST use runtime/rust/bridge.asm. The Rust bridge ingress accepts that
four-byte stack, preserves EBP and the C callee-saved state, realigns ESP before
calling C, then restores the original Rust stack. Arbitrary direct Rust→C ABI
compatibility is not claimed. Source-built core atomic capability flags are
zero, and floating instructions remain forbidden in linked programs.
