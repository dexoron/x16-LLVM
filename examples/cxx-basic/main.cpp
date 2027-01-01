#include <pros/startup.h>
#include <pros/output.h>
extern volatile int state;
struct First { First() { state=19; } ~First() { if(state!=24) pros_exit(61); state=26; } } first __attribute__((init_priority(200)));
struct Local { ~Local() { state+=3; } };
extern "C" int other();
int pros_main(const char *args) {
 (void)args;
 if (state!=20 || other()!=7) return 1;
 { Local local; }
 if(state!=23) return 2;
 state=25;
 return pros_write_text("C++ OK\r\n",8);
}
volatile int state;
