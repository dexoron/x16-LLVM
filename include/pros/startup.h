#ifndef PROS_STARTUP_H
#define PROS_STARTUP_H
/* args is a private NUL-terminated copy, at most 255 bytes. */
int pros_main(const char *args);
/* A status is a test/debug result, not a native shell exit code. */
_Noreturn void pros_exit(int status);
#endif
