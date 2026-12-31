extern void print(const char *);
extern void emit(int);
extern int test_sys(void), test_timer(void), test_tasks(void), test_safe(void), test_full(void), test_esp(void), test_full_yield(void);
volatile int global = 41;
static int static_value = 7;
volatile int uninitialized;
struct pair { int x; int y; };
__attribute__((noinline)) static int addpair(struct pair *p) { return p->x + p->y; }
__attribute__((noinline)) static int more(void) {
    int a[3] = { 4, 5, 6 };
    struct pair p = { a[0], a[2] };
    int (*fn)(struct pair *) = addpair;
    volatile unsigned long long x = 0x100000003ULL;
    volatile unsigned long long y = 9;
    return fn(&p) == 10 && a[1] == 5 && x * y == 0x90000001bULL;
}
__attribute__((noinline)) static int f(int *p, int x) { *p += x; return *p + global + static_value; }
int main(void) {
    int local = 3;
    int *p = &local;
    int result = f(p, 5);
    if (result == 56 && local == 8 && p == &local && uninitialized == 0) {
        print("LLVM C PASS\r\n");
        emit('P');
    } else { print("LLVM C FAIL\r\n"); emit('F'); }
    emit(more() ? 'M' : 'm');
    emit(test_full() ? 'R' : 'r');
    emit(test_sys() ? 'S' : 's');
    emit(test_timer() ? 'T' : 't');
    emit(test_tasks() ? 'Y' : 'y');
    emit(test_safe() ? 'A' : 'a');
    emit(test_esp() ? 'H' : 'h');
    emit(test_full_yield() ? 'V' : 'v');
    return 0;
}
