extern int sleep_probe(void), foreground_probe(void), key_probe(void);
extern void emit(int);
int main(void) { emit(sleep_probe()?'S':'s'); emit(foreground_probe()?'F':'f'); emit(key_probe()?'K':'k'); return 0; }
