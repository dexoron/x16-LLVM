typedef unsigned long long u64;
volatile int global = 3;
static int hidden = 7;
__attribute__((noinline)) int sum(int x, int y) { int local = x + y; return local + global + hidden; }
int call(int x) { int a[2] = {x, 4}; return sum(a[0], a[1]); }
u64 wide(u64 a, u64 b) { return a * b; }
double fp(double a, double b) { return a + b; }
int *ptr(int *p) { return p + 1; }
