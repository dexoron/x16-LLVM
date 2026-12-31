#include <stddef.h>
extern void *memcpy(void *,const void *,size_t), *memmove(void *,const void *,size_t), *memset(void *,int,size_t);
extern void emit(int);
int main(void) {
 char a[9]; char b[9]="abcdefgh";
 if(memset(a,'x',8)!=a || a[7]!='x' || memcpy(a,b,8)!=a || a[4]!='e') { emit('m'); return 0; }
 if(memmove(a+2,a,6)!=a+2 || a[2]!='a' || a[7]!='f') { emit('m'); return 0; }
 if(memmove(a,a+2,6)!=a || a[0]!='a' || a[5]!='f') { emit('m'); return 0; }
 emit('M'); return 0;
}
