#include <stdarg.h>
struct triple { int a,b,c; };
__attribute__((noinline)) struct triple transform(struct triple p, int k) { struct triple r = {p.a+k,p.b-k,p.c*2}; return r; }
__attribute__((noinline)) int varsum(int n, ...) { va_list v; va_start(v,n); int s=0; for(int i=0;i<n;++i)s+=va_arg(v,int); va_end(v);return s; }
