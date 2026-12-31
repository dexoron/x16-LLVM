# Original-OS experimental environment

Baseline OS revision: `61f3902e5c4f64377a7341e7f865bb331eb15490`.
Only original source is assembled, with its existing NO_LOGO_DISPLAY switch.
Tests copy the original floppy and configure FIRST_B=0 and XMS=OFF on the copy.
No source/configuration changes are made to OS, LLVM or DCR checkouts.

Initial admitted services: bounded nonblocking text, version and native return.
No additional resident handlers, intentional IVT modification, foreign tasks,
switching services, input, files, timers or general OS allocation are admitted
to the C API. The test supervisor uses a native allocation solely to force a
second load base; it leaks this test block until its disposable VM is stopped.

Stock IRQ/BIOS preservation is **not fully audited**. Successful emulator tests
do not certify arbitrary firmware or residents. SDK syscall saves protect their
own sampled boundaries; they cannot repair asynchronously corrupted upper
registers during ordinary compiled code. Global heap free and foreground
sleep/input defects described by the research remain unrepaired.

QEMU 486 with FPU disabled is the fast result runner. Bochs built for CPU level
3 is required as the complementary i386/segment-limit runner: QEMU's failure
to fault a research access at 0x10000 is not permission for such accesses.
Physical hardware, Windows/macOS hosts and alternate firmware are unqualified.

Every run captures source revision, exact command, program, emulator, firmware
and disk hashes, observed results and deadline. AUTOEXEC emits readiness;
there are no guessed boot sleeps. A missing marker, nonzero result, failed
native return or unchanged load base is a failed test.
