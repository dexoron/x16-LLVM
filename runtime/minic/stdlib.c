#include <stdlib.h>
#include <string.h>
#include <pros/arena.h>
#include <pros/startup.h>
void *malloc(size_t size) { return pros_arena_alloc(size,16); }
void free(void *ptr) { (void)pros_arena_free(ptr); }
void *calloc(size_t count, size_t size) {
    if (size && count > (size_t)-1 / size) return 0;
    size_t n = count*size; void *p = malloc(n);
    if (p) memset(p,0,n);
    return p;
}
void *realloc(void *ptr, size_t size) {
    if (!ptr) return malloc(size);
    if (!size) { free(ptr); return 0; }
    size_t old = pros_arena_size(ptr);
    if (!old) return 0;
    void *p = malloc(size);
    if (!p) return 0;
    memcpy(p,ptr,old < size ? old : size); free(ptr); return p;
}
_Noreturn void abort(void) { pros_exit(-5); }
