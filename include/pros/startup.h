#ifndef PROS_STARTUP_H
#define PROS_STARTUP_H
#ifdef __cplusplus
extern "C" {
#define PROS_NORETURN [[noreturn]]
#else
#define PROS_NORETURN _Noreturn
#endif
int pros_main(const char *args);
PROS_NORETURN void pros_exit(int status);
#ifdef __cplusplus
}
#endif
#endif
