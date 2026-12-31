#ifndef PROS_OUTPUT_H
#define PROS_OUTPUT_H
#include <stdint.h>
/* 0 success, -1 bad span, -2 embedded NUL or length > 255. */
int pros_write_text(const char *text, uint32_t length);
uint32_t pros_version(void);
#endif
