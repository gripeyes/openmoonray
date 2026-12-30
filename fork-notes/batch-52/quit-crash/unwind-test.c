#include <execinfo.h>
#include <signal.h>
#include <stdio.h>
#include <unistd.h>
#include <stdlib.h>
static void h(int s, siginfo_t*i, void*c){ void*b[20]; int n=backtrace(b,20); backtrace_symbols_fd(b,n,1);
  ucontext_t*u=c; printf("pc %p lr %p\n",(void*)u->uc_mcontext->__ss.__pc,(void*)u->uc_mcontext->__ss.__lr); fflush(stdout); _exit(0);}
__attribute__((noinline)) int leaf(int x){ __asm__ volatile(""); return x+1; }
__attribute__((noinline)) int leaffault(int*p){ return *p; }
__attribute__((noinline)) int framed(int*p){ int r=leaf(1); __asm__ volatile("":::"memory"); r+=*p; r+=leaf(r); return r; }
__attribute__((noinline)) int framed2(int*p){ int r=leaf(1); r+=leaffault(p); r+=leaf(r); return r; }
int main(int c,char**v){ struct sigaction a={0}; a.sa_sigaction=h; a.sa_flags=SA_SIGINFO; sigaction(SIGSEGV,&a,0); volatile int r= c>1? framed2((int*)8):framed((int*)8); return r; }
