#include <stdarg.h>
#include <stdint.h>
struct triple { int a, b, c; };
struct triple transform(struct triple v, int n) {
    struct triple r = {v.a + n, v.b - n, v.c * 2}; return r;
}
int variadic(int count, ...) {
    va_list ap; va_start(ap, count); int sum = 0;
    for (int i = 0; i < count; ++i) sum += va_arg(ap, int);
    va_end(ap); return sum;
}
int c_target(int x, int y) { return x * 3 + y; }
uint64_t unsigned_div(uint64_t a, uint64_t b) { return a / b; }
uint64_t unsigned_mod(uint64_t a, uint64_t b) { return a % b; }
int64_t signed_div(int64_t a, int64_t b) { return a / b; }
int64_t signed_mod(int64_t a, int64_t b) { return a % b; }
