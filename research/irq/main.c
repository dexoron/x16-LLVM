extern int irq_probe(void);
extern void emit(int);
int main(void) { emit(irq_probe() ? 'I' : 'i'); return 0; }
