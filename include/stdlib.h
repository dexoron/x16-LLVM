#ifndef PROS_STDLIB_H
#define PROS_STDLIB_H
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
void *malloc(size_t);
void *calloc(size_t, size_t);
void *realloc(void *, size_t);
void free(void *);
#ifdef __cplusplus
[[noreturn]] void abort(void);
#else
_Noreturn void abort(void);
#endif
#ifdef __cplusplus
}
#endif
#endif
