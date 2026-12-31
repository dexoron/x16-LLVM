extern int flags_probe(void),yield_flags(void); extern void emit(int);
int main(void) { emit(flags_probe()?'F':'f'); emit(yield_flags()?'D':'d'); return 0; }
