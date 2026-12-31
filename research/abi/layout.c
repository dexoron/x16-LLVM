#define E(T) (unsigned char)sizeof(T),(unsigned char)_Alignof(T)
enum kind { ZERO, ONE };
struct layout { char a; int b; short c; };
union mix { char c; long long x; double d; };
const unsigned char abi_layout[] = {
 E(_Bool), E(char), E(short), E(int), E(long), E(long long), E(float), E(double), E(long double), E(void*), E(enum kind), E(struct layout), E(union mix),
 (unsigned char)__builtin_offsetof(struct layout,a), (unsigned char)__builtin_offsetof(struct layout,b), (unsigned char)__builtin_offsetof(struct layout,c)
};
