extern void emit(int);
typedef struct { unsigned gpr[10]; unsigned short seg[7]; } snap;
extern snap *capture_output(void), *capture_fs(void), *capture_video(void), *capture_key(void);
static void hex(unsigned x,int n) { for(int i=n-1;i>=0;--i) { int d=(x>>(i*4))&15; emit(d<10?'0'+d:'A'+d-10); } }
static void dump(char tag, snap *s) {
 emit(tag); unsigned *p=s->gpr; for(int i=0;i<10;++i)hex(p[i],8);
 unsigned short *q=s->seg; for(int i=0;i<7;++i)hex(q[i],4); emit('\n');
}
int main(void) { dump('O',capture_output()); dump('F',capture_fs()); dump('V',capture_video()); dump('K',capture_key()); return 0; }
