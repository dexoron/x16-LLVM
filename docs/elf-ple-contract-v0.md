# Closed ELF to PLE producer contract v0

Inputs are SDK-produced integer C objects, SDK assembly adapters and the curated
compiler-rt archive. User inline assembly, arbitrary ELF, host objects, external
archives, bitcode, LTO, raw physical/segment constants and far pointers are not
admitted. `pros-clang -c` writes object hash/target/compiler/source/flags to a
sidecar. Linking requires that sidecar and validates the object and decoded ISA.
The SDK archive is built from pinned sources and verified against its manifest.
Manifests are reproducibility evidence from a trusted local producer, not signed
attestations and not proof of arbitrary machine-code intent. Do not feed a
handcrafted manifest to bypass the producer restriction.

LLD 23.1.5 uses `ld/pros-single.ld`, static linking, no undefined symbols and
`--emit-relocs`. The driver saves input hashes, script hash, ELF hash, flags and
tool identities. ELF must be System V little-endian ELF32-i386 ET_EXEC, with
entry `_start=0x10` and retained symbols/relocations. Only `.text` RX, `.rodata` R,
`.data` RW and `.bss` NOBITS RW are allocated. Read-only SHF_MERGE/SHF_STRINGS
metadata from LLD is allowed. TLS/dynamic/GOT/constructor sections are rejected.
File/virtual mapping, nonoverlap, alignment, VMA=LMA and load permissions are
checked. Unclaimed load bytes must be zero alignment padding. Named BSS/image
symbols must match their sections. STT_FILE absolute debug names are metadata;
absolute **address** symbols are forbidden.

REL relocation roles:

| Kind | Admitted role | Check |
|---|---|---|
| R_386_16 | Reviewed SDK adapter 16-bit offset | Same-segment symbol; value lies in its extent; no wrap |
| R_386_32 | C pointer or adapter 32-bit offset | Same-segment symbol; value lies in its extent |
| R_386_PC32 | 66 E8 / 66 E9 near call/jump | Executable symbol S, exact encoded `S-P-4` modulo 2^32 |

Section-symbol addends may select bytes or one-past that section. Named symbol
addends must remain within declared symbol size (zero-sized labels permit zero
addend). These are restricted roles, not universal meanings of ELF relocation
numbers. All relocation fields must be inside their target and cannot overlap;
other relocation kinds, undefined/nonallocated/absolute targets and other
PC-relative instruction forms fail. Completeness comes from the controlled LLD
producer; merely finding a relocation cannot establish arbitrary provenance.

PLE v1 has one entry and stack segment ID 0, SP fffe, one load table record,
payload at 1050, with offsets below 10 zero. BSS is materialized as zero bytes,
then CRT zeros it again. Whole file, payload and original loader arena rounding
are checked. An independent PLE verifier checks the encoded result before it
is returned. CLI conversion writes a temporary file then atomically replaces
the final PLE; errors preserve an existing final output.

Converter limits: <=16 MiB ELF, <=4096 sections, <=32 program headers and <=1 MiB
per symbol table. It validates the closed format, not program memory safety,
all possible addend roles or the OS loader's handling of external corrupt PLE.

## A2/A4 admitted extensions

The image/BSS end is now aligned to 16 and defines __heap_begin. Only the exact
absolute boundary __heap_end=dff0 is admitted; relocation values to that symbol
must equal dff0 and use R_386_16/R_386_32. A margin remains below e000. Other
absolute address symbols still fail. The report includes actual heap capacity.

A known .init_array section (SHT_INIT_ARRAY, SHF_ALLOC|SHF_WRITE) is admitted for
C++ initializers, with a canonical empty PROGBITS variant when no constructors
exist. The converter verifies start/end, size/alignment, code-range pointers
and retained pointer relocation coverage for every slot. Other constructor,
unwind, TLS or dynamic mechanisms are not supported.

The producer now uses section GC while retaining init_array, and discards
unneeded .eh_frame CFI metadata for its no-exceptions/panic-abort profile.
Rust archives are admitted only through the explicit experimental opt-in,
source builder, profile identity and hash sidecar. All members are parsed as
ELF32-i386; only selected linked instructions are ISA-qualified. Standard
memory references are redirected to documented Rust alignment bridges.
