extern int rust_add(int,int);
extern unsigned rust_slice_sum(const unsigned char *, unsigned);
extern void emit(int);
int main(void) {
  unsigned char data[4]={1,2,3,4};
  emit(rust_add(9,7)==34 && rust_slice_sum(data,4)==10 ? 'R' : 'r');
  return 0;
}
