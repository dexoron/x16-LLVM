#include <pros/startup.h>
#include <stdint.h>
extern int rust_add(int,int), rust_check_callback(int (*)(int)), rust_message(void);
extern uint32_t rust_slice_sum(const uint8_t *, unsigned);
extern unsigned rust_copy(uint8_t *, const uint8_t *, unsigned);
struct triple {int a,b,c;};
extern struct triple rust_transform(struct triple);
int c_callback(int value) {return value*5;}
int pros_main(const char *args) {
 (void)args;
 uint8_t data[4]={1,2,3,4}, source[64], dest[64];
 for (unsigned i=0;i<64;i++) {source[i]=(uint8_t)(i+1);dest[i]=0;}
 if(rust_copy(dest,source,64)!=64) return 4;
 for (unsigned i=0;i<64;i++) if(dest[i]!=source[i]) return 3;
 struct triple v={2,9,7}, r=rust_transform(v);
 if(r.a!=6 || r.b!=5 || r.c!=14) return 1;
 if(rust_add(9,7)!=34 || rust_slice_sum(data,4)!=10 || rust_check_callback(c_callback)!=35) return 2;
 return rust_message();
}
