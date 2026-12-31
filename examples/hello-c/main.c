#include <pros/startup.h>
#include <pros/output.h>
int pros_main(const char *args) {
    (void)args;
    static const char message[] = "Hello from Clang on x16-PRos!\r\n";
    return pros_write_text(message, sizeof(message) - 1);
}
