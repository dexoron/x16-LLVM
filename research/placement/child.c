extern void emit(int); extern unsigned code_segment(void);
volatile int data = 1234;
int main(void) { unsigned s=code_segment(); emit('c'); for(int n=12;n>=0;n-=4) { int d=(s>>n)&15; emit(d<10 ? '0'+d : 'A'+d-10); } emit(data==1234 ? 'P' : 'F'); return 0; }
