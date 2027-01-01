#ifndef PROS_ARENA_H
#define PROS_ARENA_H
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
/* Bounded private heap; alignment is a power of two, <=4096. Zero size fails.
 * At most 64 live allocations. NULL on exhaustion/invalid alignment.
 * free(NULL)=0; invalid/interior/double free=-1, without modifying the heap. */
void *pros_arena_alloc(size_t size, size_t alignment);
int pros_arena_free(void *ptr);
size_t pros_arena_size(const void *ptr);
#ifdef __cplusplus
}
#endif
#endif
