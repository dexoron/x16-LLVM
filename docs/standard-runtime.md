# Standard runtime work: current scope

The first standard-runtime increment is a small C library surface, not a hosted
libc or a promise of C/C++/Rust standard library compatibility.

Implemented: memcpy/memmove/memset/memcmp/strlen, malloc/calloc/realloc/free/abort.
The allocator uses only [__heap_begin,__heap_end), within the common segment;
__heap_begin equals the 16-byte-aligned end of materialized BSS/image, __heap_end
is dff0. The dff0..e000 interval is a collision margin. No native OS heap call
is used. The existing OS free defect is not repaired or bypassed with an
unverified system API. 64 live allocations maximum, power-of-two alignments
1..4096, NULL on invalid size/alignment/exhaustion. Zero-size allocation returns
NULL. Invalid or double frees fail without modifying the arena; the lower-level
pros_arena_free returns -1, whereas free has no error return. malloc uses
16-byte alignment. calloc checks multiplication overflow and clears bytes;
realloc preserves the original allocation on failure. No errno, streams,
locale, wide characters, floating-point math or hosted startup are provided.

C++ gets constructors, automatic and bounded global destruction in a separate
opt-in profile. A full libc++, STL, operator new/delete, exceptions and RTTI are
not provided. Global destructors consume 32 registrations; overflow terminates
with diagnostic status -7, rather than silently dropping a destructor.

Rust gets an opt-in integer no_std/core experiment with explicit ABI bridges.
Rust alloc/std, a global allocator, files, networking and threading remain
unimplemented. Adding the C allocator does not make Rust alloc/std available.
The approved A scope excludes alloc/std; any broader library port requires its
own dependencies and acceptance, and the known kernel/IRQ limitations remain.

Next runtime work is bounded C conversions and additional string APIs, allocator
stress/budget measurements, argument/stack edge cases and audited OS I/O. Only
then can larger library subsets be measured against the remaining segment.
