# Historical research inputs

Sources, small textual outputs and selected screenshots from the design phase
are archived here. They are evidence for their exact experiments, not the
current SDK acceptance suite; use `../tests` and `../docs/validation.md` for that.

Disk images, compiled objects/programs, vendor checkouts, build directories and
`../research.zip` are generated local artifacts excluded from Git. No original
OS, LLVM or DCR source is vendored in this directory.

Legacy build scripts expect `base.img` in each experiment directory. Prepare a
copy of the built original OS floppy (`../../x16-PRos/disk_img/x16pros.img` from
this directory), configure CONF.DIR/FIRST_B.CFG to `0` on that copy using mtools,
and copy it to each experiment's `base.img`. Individual experiments may also
configure XMS on their disposable images. Never overwrite the original disk.

Bochs inputs: upstream https://github.com/bochs-emu/Bochs, tag REL_3_1_FINAL,
commit 30cfd566ecc8deb33e56e801e32b444a7041b6d2, checked out under
`bochs/source`. The expected source directory is `bochs/source/bochs`.
The existing out-of-tree `bochs/build386` executable was configured for CPU
level 3 and the nogui display, with a matching config.h. A level-4 build lived
under `bochs/build`. Firmware is the upstream `bios/BIOS-bochs-legacy` and
`/usr/share/qemu/vgabios-stdvga.bin`. Configuration/build logs are retained;
vendor source and compiled binaries must be acquired/built separately.

LLVM/compiler-rt is the pinned Git submodule at `../third_party/llvm-project`.
Optional DCR experiments require the original adjacent DCR checkout. Rust
research depends on its recorded toolchain and rust-src; generated Cargo target
directories are excluded. None of these research dependencies is a promise of
C++/Rust/DCR support in v0.1.0-experimental.
