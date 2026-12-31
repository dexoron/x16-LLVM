extern void emit(int);
volatile int a=19, b;
int main(void) { int x=5; b=a+x; emit(b==24?'P':'p'); return 0; }
