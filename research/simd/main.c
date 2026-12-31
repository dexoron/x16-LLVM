extern int simd_probe(void); extern void emit(int);
int main(void) { emit(simd_probe()?'X':'x'); return 0; }
