#include <stdint.h>
#include <stdio.h>
#define NT 1024
#define NR 50000
static uint64_t seed = 12345;
static inline float rnd(void){ seed=(seed*1664525u+1013904223u)%4294967296ull; return (float)(seed>>8)/16777216.0f; }
