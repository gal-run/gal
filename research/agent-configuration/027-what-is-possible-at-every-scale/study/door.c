/* The five rules of rule.c in a program that starts, decides about one action and ends.     cc -O2 -static -o door study/door.c && ./door model read src/main.c */
#define main counting
#include "rule.c"
#undef main
int main(int n, char **a) { return n == 4 ? decide(FIVE, 5, a[1], a[2], a[3]) : 2; }
