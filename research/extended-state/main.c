extern int state_probe(void), state_safe_probe(void);
extern void emit(int);
int main(void) { emit(state_probe()?'X':'x'); emit(state_safe_probe()?'W':'w'); return 0; }
