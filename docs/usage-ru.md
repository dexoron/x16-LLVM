# x16-LLVM v0.2.0-experimental: как пользоваться

Это экспериментальный SDK для оригинальной x16-PRos: Intel 80386+, Real Mode,
один общий сегмент CS/DS/SS размером 64 КиБ. В него должны поместиться код,
данные, BSS, приватный heap и стек. Это не готовая замена обычному Linux/Windows
компилятору и не полная реализация стандартных библиотек.

## Подготовка

Проверенное окружение — Linux. Нужны Python 3, Clang/LLD/llvm-ar 23.1.5,
NASM и GNU objdump. Для Rust дополнительно нужны rustc 1.100.1 с LLVM 23.1.5,
Cargo, rust-src и llvm-objcopy. Rust-сборщик работает offline: необходимые Cargo
зависимости сборки core должны уже присутствовать в локальном кеше; их отсутствие
приведёт к ошибке. Проверки в ОС требуют QEMU, mtools и собранную оригинальную
x16-PRos в соседней директории `../x16-PRos`.

После клонирования репозитория выполняйте команды из его корня:

```sh
git submodule update --init --depth 1 third_party/llvm-project
python3 scripts/build-sdk.py
```

Скрипт собирает CRT и target-runtime из исходников, включая compiler-rt.
Не подставляйте библиотеки хост-системы. Артефакты находятся в `build/`.

## C

Сборка примера:

```sh
tools/pros-clang -O2 --pros-save-temps examples/hello-c/main.c -o build/hello.ple
```

Минимальная программа определяет `pros_main`, а не hosted `main`:

```c
#include <pros/startup.h>
#include <pros/output.h>
int pros_main(const char *args) {
    (void)args;
    return pros_write_text("Hello!\r\n", 8);
}
```

Для собственного файла замените `examples/hello-c/main.c` на его путь.
Раздельная компиляция:

```sh
tools/pros-clang -O2 -c main.c -o build/main.o
tools/pros-clang build/main.o -o build/main.ple
```

Сохраняйте `main.o.pros.json` рядом с объектом: драйвер проверяет provenance.
Обычные host-объекты и произвольные сторонние `.a` не принимаются.

**Что работает:** freestanding integer C11; выбранные C17-возможности без
заявления полной конформности; целые 8/16/32/64 бит; структуры, указатели,
срезы через указатель/размер, variadic-вызовы в проверенных тестах; BSS и
инициализированные данные; вывод, версия ОС, возврат и `pros_exit`;
`memcpy/memmove/memset/memcmp/strlen`; `malloc/calloc/realloc/free/abort`.
Проверены O0/O1/O2/O3/Os/Oz.

**Ограничения:** аргументы — одна строка до 255 байт, не argc/argv. Вывод —
до 255 байт за вызов без встроенных NUL; для первых программ используйте ASCII.
Heap ограничен остатком сегмента, одновременно не более 64 аллокаций; malloc
выравнивает на 16 байт, при исчерпании возвращает NULL. Это не полный libc.
Нет printf/stdio, файлового SDK, блокирующего ввода, потоков, поддерживаемых
переключающих задач вызовов, float/double arithmetic, TLS, PIC или LTO.
Подробнее: [runtime](standard-runtime.md), [ABI](abi-v0.md).

## C++

```sh
tools/pros-clang++ --pros-experimental-cxx -O2 --pros-save-temps examples/cxx-basic/main.cpp examples/cxx-basic/other.cpp -o build/cxx.ple
```

Для своей программы подключите `<pros/startup.h>` и определите
`int pros_main(const char *args)`; этот заголовок задаёт нужное C linkage.
Передавайте свои `.cpp` вместо двух файлов примера. Для раздельной компиляции
используйте тот же `pros-clang++ --pros-experimental-cxx` с `-c`, затем линкуйте
SDK-объекты с тем же opt-in.

**Что работает:** ограниченный integer C++17; несколько единиц трансляции,
глобальные конструкторы с проверенным порядком, автоматические деструкторы,
регистрация глобальных деструкторов и обратный порядок завершения. Деструкторы
вызываются при обычном возврате и `pros_exit`. Проверены все шесть уровней
оптимизации, как для C.

**Что не предоставляется:** STL/libc++, iostream, exceptions, RTTI, реализация
operator new/delete, thread-safe statics, TLS и динамическая загрузка. Нет
обещания поддержки любого C++17-кода. Вместо стандартных C++ заголовков
используйте имеющиеся SDK C-заголовки; это не полный набор freestanding headers.
Таблица глобальных деструкторов имеет 32 записи; переполнение завершает
программу с диагностическим статусом -7. Ограничения памяти и системного API
общие с C. Подробности: [C++ profile](cxx-experimental.md).

## Rust

Rust пока собирается как `no_std` staticlib и линкуется с небольшим C entry.
Готовый пример содержит оба компонента:

```sh
python3 scripts/build-rust.py examples/rust-no-std/Cargo.toml --opt 2 --output build/librust-example.a
tools/pros-clang --pros-experimental-rust -O2 --pros-save-temps examples/rust-no-std/main.c build/librust-example.a -o build/rust.ple
```

Для своего проекта возьмите за основу `examples/rust-no-std`: сохраните
`crate-type = ["staticlib"]`, `panic = "abort"`, `#![no_std]` и panic handler.
Экспортируйте выбранные функции как `extern "C"` с `#[no_mangle]`, описывайте
общие структуры через `#[repr(C)]`, вызывайте их из C `pros_main`. Сборщику
передавайте свой Cargo.toml и путь выходного архива; рядом сохраняется `.pros.json`.

**Что проверено:** integer-функции, repr(C) aggregate return, выбранные операции
core над срезом C-памяти, копирование через memory bridge, C callback с проверкой
выравнивания, вывод и panic с возвратом в нативную вызывающую программу.
Режимы — только `--opt 2`, `--opt s`, `--opt z`.

**Важная граница ABI:** этот Rust-target выравнивает исходящие вызовы на 4 байта,
наш C ABI требует 16. Поэтому Rust вызывает C только через проверенные мосты:
`pros_rust_exit`, `pros_rust_write_text`, `pros_rust_call_i32`. Системные memory
references сборщик перенаправляет на аналогичные мосты. Прямые неадаптированные
внешние вызовы отвергаются. Объявления мостов и panic handler есть в примере.

**Что не работает/не квалифицировано:** Rust std, alloc, Vec/String/Box, глобальный
Rust-аллокатор, атомики, потоки, float, произвольные crates и общая совместимость
Rust↔C ABI. Наличие C malloc не подключает Rust alloc. Используются нестабильные
custom target/build-std и RUSTC_BOOTSTRAP=1. O0 превысил лимит секций ELF-парсера;
O0/O1/O3 не включены в разрешённые режимы. Некоторые формы кода приводят к PC16
relocation и отклоняются; успешная сборка core не означает поддержку всех core
API. Подробности: [Rust profile](rust-experimental.md).

## Запуск результата и диагностика

Для каждого языка конечный результат — `.ple`. Перенесите его на диск x16-PRos
и запустите по имени в shell ОС. Для проверки на одноразовой копии образа:

```sh
python3 tests/harness/run_guest.py build/hello.ple --output test-results/my-hello
python3 tests/harness/run_guest.py build/cxx.ple --output test-results/my-cxx
python3 tests/harness/run_guest.py build/rust.ple --output test-results/my-rust
```

Harness ожидает нулевой результат, два запуска по разным базам и оба нативных
возврата. Ненулевой результат пользовательской программы считается ошибкой
теста. Код возврата C/Rust отображается через тестовый debug-канал; он не является
обычным exit status shell ОС. Журнал и `result.json` находятся в указанном каталоге.

`--pros-save-temps` сохраняет `.elf`, `.map`, `.dis`, `.link.json` и входные
артефакты `.pros/`; `.validation.json` содержит размеры образа/heap/стека и итог
конвертации. Не отключайте проверки конвертера ради неподдерживаемой программы.

Полная реализованная матрица с Rust и Bochs:

```sh
python3 scripts/check-sdk.py --rust --bochs research/bochs/build386/bochs
```

Bochs и его firmware нужно подготовить отдельно, см. [research/README](../research/README.md).
Отсутствие Bochs не заменяется успешным QEMU-тестом. Опубликованные результаты:
[validation](validation.md), [A2/A4 results](a2-a4-validation.json).

## Общие границы версии

Это v0.2.0-experimental, а не стабильный ABI или полное выполнение ТЗ. Стек имеет
резерв 8 КиБ, но его достаточность для произвольной рекурсии/прерываний не доказана.
Произвольные IRQ/BIOS/resident handlers могут нарушить сохранность 32-битных
регистров; SDK-мосты этого не исправляют. Физическое оборудование, Windows и
macOS hosts не квалифицированы. Исходники LLVM, x16-PRos и DCR не изменяются.
Текущие этапы и оставшиеся задачи: [PROGRESS.md](../PROGRESS.md).
