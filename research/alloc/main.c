extern int alloc_probe(void);
extern void emit(int);
int main(void) { emit(alloc_probe() ? 'L' : 'l'); return 0; }
