#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <sys/mman.h>

#ifndef N
#define N 512
#endif

#ifdef GEM5
#include "gem5/m5ops.h"
#else
#define m5_work_begin(a, b)
#define m5_work_end(a, b)
#endif

static int8_t W[N][N] __attribute__((aligned(64)));
static float x[N] __attribute__((aligned(64)));
static float y[N] __attribute__((aligned(64)));

static inline int8_t ternary_val(int i, int j) {
    uint32_t v = (uint32_t)(i * 1315423911u + j * 2654435761u + 12345u);
    return (int8_t)((v % 3) - 1);
}

static void init_data(void) {
    for (int i = 0; i < N; i++) {
        x[i] = (float)((i % 17) - 8) * 0.125f;
        y[i] = 0.0f;
        for (int j = 0; j < N; j++) {
            W[i][j] = ternary_val(i, j);
        }
    }
}

static void ternary_gemv(void) {
    for (int i = 0; i < N; i++) {
        float sum = 0.0f;
        for (int j = 0; j < N; j++) {
            sum += (float)W[i][j] * x[j];
        }
        y[i] = sum;
    }
}

int main(void) {

    init_data();

    m5_work_begin(0, 0);
    ternary_gemv();
    m5_work_end(0, 0);

    volatile float sink = 0.0f;
    for (int i = 0; i < N; i++) sink += y[i];
    printf("checksum=%f\n", sink);
    return 0;
}