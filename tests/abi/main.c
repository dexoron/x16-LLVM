#include <pros/startup.h>
#include <pros/output.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
struct triple { int a, b, c; };
extern struct triple transform(struct triple, int);
extern int variadic(int, ...), c_target(int, int);
extern int numeric_tests(void);
extern int asm_check(void), asm_arguments(int, int);
_Static_assert(sizeof(void *) == 4 && sizeof(long) == 4, "near ABI");
_Static_assert(sizeof(long long) == 8 && _Alignof(long long) == 4, "wide ABI");
_Static_assert(offsetof(struct triple, c) == 8, "aggregate layout");
_Static_assert(sizeof(long double) == 12, "storage layout only");
static volatile unsigned bss[64];
static volatile unsigned initialized = 0xa5bc1234;
static int (*volatile callback)(int, int) = c_target;
int pros_main(const char *args) {
    for (unsigned i = 0; i < 64; ++i) if (bss[i]) return 10;
    if (args[0] || initialized != 0xa5bc1234) return 11;
    if (callback(3, 4) != 13 || variadic(5, 1, -2, 17, -3, 100) != 113) return 12;
    struct triple in = {2, 9, 7}, out = transform(in, 4);
    if (out.a != 6 || out.b != 5 || out.c != 14) return 13;
    char a[40], b[40];
    if (memset(a, 'A', 40) != a || memcpy(b, a, 40) != b || memcmp(a,b,40)) return 14;
    for (unsigned i = 0; i < 40; ++i) a[i] = (char)i;
    if (memmove(a+3, a, 30) != a+3) return 15;
    for (unsigned i = 0; i < 30; ++i) if (a[i+3] != (char)i) return 16;
    memmove(a, a+3, 30);
    for (unsigned i = 0; i < 30; ++i) if (a[i] != (char)i) return 17;
    if (strlen("hello") != 5 || memcmp("a", "b", 1) >= 0 || memcmp(a,a,0)) return 18;
    if (pros_write_text((const char *)0, 0) != -1) return 19;
    if (pros_write_text("a", 256) != -2 || pros_write_text("a\0b",3) != -2) return 20;
    if (pros_version() != 1) return 21;
    if (numeric_tests()) return 22;
    if (asm_check() || asm_arguments(3,4) != 13) return 24;
    if (pros_write_text("ABI OK\r\n",8)) return 23;
    return 0;
}
