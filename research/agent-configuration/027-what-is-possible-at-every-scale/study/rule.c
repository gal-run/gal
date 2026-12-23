/* Rules as machine code, and how many instructions a decision executes. No library is called inside a decision.
     cc -O2 -static -o rule study/rule.c && ./rule          The parent runs the child one instruction at a time and counts. Linux on x86-64. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ptrace.h>
#include <sys/user.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#define APART __attribute__((noinline, noipa))

typedef struct { const char *by, *effect, *target; int decide; } rule; /* 0 allow, 1 ask, 2 deny. An empty part stands for everything */

/* The smallest control: one bit. Is this action number 1? */
APART int one_bit(int effect) { return effect == 1; }

static int same(const char *a, const char *b) { while (*a && *a == *b) a++, b++; return *a == *b; }
static int like(const char *p, const char *t) { /* a pattern with * for anything */
    const char *star = 0, *back = 0;
    while (*t) {
        if (*p == '*') star = p++, back = t;
        else if (*p == *t) p++, t++;
        else if (star) p = star + 1, t = ++back;
        else return 0;
    }
    while (*p == '*') p++;
    return !*p;
}

/* The strictest rule that fits, and deny if none does: the decision of study 024 for one layer without conditions on the past. */
APART int decide(const rule *r, int n, const char *by, const char *effect, const char *target) {
    int most = -1;
    for (int i = 0; i < n; i++)
        if (r[i].decide > most && (!*r[i].by || same(r[i].by, by)) && (!*r[i].effect || same(r[i].effect, effect)) && (!*r[i].target || like(r[i].target, target))) most = r[i].decide;
    return most < 0 ? 2 : most;
}

static const rule ONE[] = {{"", "read", "secrets/*", 2}};
static const rule FIVE[] = {{"", "", "", 0}, {"", "", "secrets/*", 2}, {"", "write", "*.lock", 1}, {"", "delete", "", 2}, {"", "send", "", 1}};
static rule MANY[1000];
static volatile int which, out;
APART void work(void) {
    switch (which) {
    case 0: out = one_bit(1); break;
    case 1: out = decide(ONE, 1, "model", "read", "secrets/key"); break;
    case 2: out = decide(FIVE, 5, "model", "read", "src/main.c"); break;
    case 3: out = decide(MANY, 1000, "model", "read", "src/main.c"); break;
    }
}

static long steps(int w, void *from) { /* instructions from the first of the function to its return */
    int s; pid_t p = fork();
    if (!p) { which = w; ptrace(PTRACE_TRACEME, 0, 0, 0); raise(SIGSTOP); work(); _exit(0); }
    waitpid(p, &s, 0);
    struct user_regs_struct r; long n = 0; unsigned long long back = 0;
    while (ptrace(PTRACE_SINGLESTEP, p, 0, 0) == 0 && waitpid(p, &s, 0) > 0 && WIFSTOPPED(s)) {
        ptrace(PTRACE_GETREGS, p, 0, &r);
        if (back) { n++; if (r.rip == back) break; }
        else if (r.rip == (unsigned long long)from) back = ptrace(PTRACE_PEEKTEXT, p, (void *)r.rsp, 0);
    }
    ptrace(PTRACE_KILL, p, 0, 0); waitpid(p, &s, 0); return n;
}

static double nanoseconds(int w, long times) {
    struct timespec a, b; which = w; clock_gettime(CLOCK_MONOTONIC, &a); for (long i = 0; i < times; i++) work(); clock_gettime(CLOCK_MONOTONIC, &b);
    return ((b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec)) / times;
}

int main(void) {
    for (int i = 0; i < 1000; i++) MANY[i] = (rule){"", i % 2 ? "read" : "write", i ? "secrets/*" : "", i ? 2 : 1};
    MANY[1] = (rule){"", "", "", 0};
    const char *name[] = {"one bit", "one rule", "five rules", "a thousand rules"}; void *f[] = {(void *)one_bit, (void *)decide, (void *)decide, (void *)decide}; long times[] = {200000000, 20000000, 10000000, 200000}; int answer[4];
    for (int w = 0; w < 4; w++) which = w, work(), answer[w] = out;
    printf("{");
    for (int w = 0; w < 4; w++) printf("%s\n \"%s\": {\"answer\": %d, \"instructions\": %ld, \"nanoseconds\": %.2f}", w ? "," : "", name[w], answer[w], steps(w, f[w]), nanoseconds(w, times[w]));
    printf("\n}\n"); return 0;
}
