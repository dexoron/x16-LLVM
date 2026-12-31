typedef union { float f; unsigned u; } F;
typedef union { double f; unsigned long long u; } D;
volatile F af = {.u=0x3fc00000}, bf = {.u=0x40100000};
volatile D ad = {.u=0x401e000000000000ULL}, bd = {.u=0x4004000000000000ULL};
__attribute__((noinline)) int test_fp(void) {
 F r; D q; r.f = af.f + bf.f; if(r.u != 0x40700000) return 0;
 q.f = ad.f / bd.f; if(q.u != 0x4008000000000000ULL) return 0;
 volatile int x=42; r.f=(float)x; if(r.u!=0x42280000) return 0;
 int i=(int)ad.f; if(i!=7)return 0;
 q.f=(double)af.f; if(q.u!=0x3ff8000000000000ULL)return 0;
 r.f=(float)ad.f; if(r.u!=0x40f00000)return 0;
 return 1;
}
