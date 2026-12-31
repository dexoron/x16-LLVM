extern "C" void emit(int);
volatile int state;
struct Global { Global() { state=19; } } global;
struct Local { ~Local() { state += 3; } };
extern "C" int main() {
 if(state!=19) { emit('g'); return 0; }
 { Local x; (void)x; }
 emit(state==22 ? 'X' : 'x');
 return 0;
}
