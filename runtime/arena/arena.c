#include <pros/arena.h>
#include <stdint.h>
extern uintptr_t pros_heap_begin(void), pros_heap_end(void);
static struct { uintptr_t start; size_t length; } slots[64];
void *pros_arena_alloc(size_t size, size_t alignment) {
    uintptr_t begin = pros_heap_begin(), end = pros_heap_end();
    if (!size || !alignment || alignment > 4096 || (alignment & (alignment-1))) return 0;
    unsigned slot = 0;
    while (slot < 64 && slots[slot].length) ++slot;
    if (slot == 64) return 0;
    uintptr_t candidate = (begin + alignment-1) & ~(alignment-1);
    for (unsigned attempt = 0; attempt <= 64; ++attempt) {
        if (candidate > end || size > end-candidate) return 0;
        unsigned i;
        for (i = 0; i < 64; ++i) {
            if (slots[i].length && candidate < slots[i].start+slots[i].length &&
                slots[i].start < candidate+size) {
                candidate = (slots[i].start+slots[i].length+alignment-1) & ~(alignment-1);
                break;
            }
        }
        if (i == 64) {
            slots[slot].start = candidate; slots[slot].length = size;
            return (void *)candidate;
        }
    }
    return 0;
}
int pros_arena_free(void *ptr) {
    if (!ptr) return 0;
    for (unsigned i = 0; i < 64; ++i)
        if (slots[i].length && slots[i].start == (uintptr_t)ptr) {
            slots[i].length = 0; return 0;
        }
    return -1;
}
size_t pros_arena_size(const void *ptr) {
    for (unsigned i = 0; i < 64; ++i)
        if (slots[i].length && slots[i].start == (uintptr_t)ptr) return slots[i].length;
    return 0;
}
