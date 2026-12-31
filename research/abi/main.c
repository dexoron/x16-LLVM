#include <stdarg.h>
#include <stddef.h>
extern void emit(int);
extern int test_fp(void);
typedef long long i64;
typedef unsigned long long u64;
struct triple { int a,b,c; };
extern struct triple transform(struct triple p, int k);
extern struct triple asm_transform(struct triple p, int k);
extern int asm_calls_transform(void);
extern int varsum(int n, ...);
__attribute__((noinline)) int c_target(int x, int y) { return x*3+y; }
extern int asm_caller(int), asm_callee(int,int), test_callee_saved(void);
volatile i64 n = -9876543210123LL, d = 12345;
volatile u64 un = 0xfedcba9876543210ULL, ud = 1234567;
static void record(int ok, int c) { emit(ok ? c : c + ('a'-'A')); }
int main(void) {
 struct triple p={2,9,7}; struct triple z=transform(p,4);
 record(z.a==6&&z.b==5&&z.c==14,'S');
 z=asm_transform(p,4);
 record(z.a==6&&z.b==5&&z.c==14&&asm_calls_transform(),'G');
 record(varsum(5,1,2,3,4,5)==15,'V');
 record(asm_callee(7,5)==26 && asm_caller(8)==29,'N');
 record(sizeof(void*)==4 && sizeof(long)==4 && sizeof(long long)==8 && _Alignof(long long)==4 && _Alignof(double)==4,'A');
 record(n/d == -800044002LL && n%d == -5433LL,'D');
 record(un/ud == 0xD8776D2EA81ULL && un%ud == 0xB209ULL,'U');
 record(test_fp(),'F');
 record(test_callee_saved(),'K');
 return 0;
}
