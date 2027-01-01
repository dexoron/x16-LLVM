#include <pros/startup.h>
extern volatile int state;
struct Verify { ~Verify() { if(state!=26) pros_exit(64); } } verify __attribute__((init_priority(101)));
struct Second {
 Second() { if(state!=19) pros_exit(62); state=20; }
 ~Second() { if(state!=25) pros_exit(63); state=24; }
} second __attribute__((init_priority(300)));
extern "C" int other() {return 7;}
