#include <pros/arena.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
int pros_main(const char *args) {
 (void)args;
 if (pros_arena_alloc(0,16) || pros_arena_alloc(1,3) || pros_arena_alloc(1,8192)) return 1;
 void *p[64];
 for (unsigned i=0;i<64;i++) {
   p[i]=pros_arena_alloc(17,1U<<(i%7));
   if (!p[i] || ((uintptr_t)p[i] & ((1U<<(i%7))-1))) return 2;
   memset(p[i],i,17);
 }
 if (pros_arena_alloc(1,1)) return 3;
 for (unsigned i=0;i<64;i++) for(unsigned j=0;j<17;j++) if(((unsigned char *)p[i])[j]!=i) return 4;
 if (pros_arena_free((char *)p[0]+1)!=-1) return 5;
 if (pros_arena_free(p[0]) || pros_arena_free(p[0])!=-1) return 6;
 void *q=pros_arena_alloc(17,1); if(q!=p[0]) return 7;
 for(unsigned i=1;i<64;i++) if(pros_arena_free(p[i])) return 8;
 pros_arena_free(q);
 unsigned char *a=calloc(32,1); if(!a || ((uintptr_t)a&15)) return 9;
 for(unsigned i=0;i<32;i++) {if(a[i]) return 10; a[i]=i;}
 if(calloc((size_t)-1,2)) return 11;
 if(realloc(a,(size_t)-1)) return 12;
 for(unsigned i=0;i<32;i++) if(a[i]!=i) return 13;
 unsigned char *b=realloc(a,64); if(!b) return 14;
 for(unsigned i=0;i<32;i++) if(b[i]!=i) return 15;
 free(b); free(0);
 void *big=pros_arena_alloc(30000,16); if(!big) return 16;
 if(pros_arena_alloc(30000,16)) return 17;
 if(pros_arena_free(big)) return 18;
 if(!pros_arena_alloc(30000,16)) return 19;
 return 0;
}
