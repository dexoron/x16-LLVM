#include <pros/startup.h>
#include <stddef.h>
/* Bounded __cxa_atexit ABI; per-image, single-threaded, no dynamic unloading. */
void *__dso_handle = &__dso_handle;
static struct { void (*fn)(void *); void *arg; } entries[32];
static unsigned count;
int __cxa_atexit(void (*fn)(void *), void *arg, void *dso) {
    (void)dso;
    if (count == 32 || !fn) pros_exit(-7);
    entries[count].fn=fn; entries[count].arg=arg; ++count; return 0;
}
void pros_finalize(void) {
    while (count) {
        --count;
        void (*fn)(void *) = entries[count].fn;
        void *arg = entries[count].arg;
        fn(arg);
    }
}
