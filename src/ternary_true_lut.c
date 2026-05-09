// ternary_true_lut.c
// TRUE precomputed LUT kernel — mirrors T-MAC/bitnet.cpp structure.
// For each tile of 4 x-values, precomputes lut_tile[256] = scalar dot products.
// Inner loop is a PURE TABLE LOOKUP: y[i] += lut_tile[Wp[i][p]]
// Access pattern on Wp: column-scan (stride = NP bytes between rows)
// This is architecturally distinct from ternary_lut.c's decode-and-multiply.
//
// Compile: gcc -O0 -static -std=c99 [-DN=512|-DN=4096] ternary_true_lut.c -o ternary_true_lut_N.x86

#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <sys/mman.h>

#ifndef N
#define N 512
#endif

#define NP ((N + 3) / 4)

#ifdef GEM5
#include "gem5/m5ops.h"
#else
#define m5_work_begin(a,b)
#define m5_work_end(a,b)
#endif

static uint8_t Wp[N][NP] __attribute__((aligned(64)));
static float   x[N]      __attribute__((aligned(64)));
static float   y[N]      __attribute__((aligned(64)));

static inline uint8_t ternary_code(int i, int j) {
    uint32_t v = (uint32_t)(i * 1315423911u + j * 2654435761u + 12345u);
    return (uint8_t)(v % 3);
}

static inline int dec2(uint8_t code) {
    return (code == 0) ? -1 : (code == 1) ? 0 : 1;
}

static void init_data(void) {
    for (int i = 0; i < N; i++) {
        x[i] = (float)((i % 17) - 8) * 0.125f;
        y[i] = 0.0f;
        for (int p = 0; p < NP; p++) {
            uint8_t packed = 0;
            for (int k = 0; k < 4; k++) {
                int j = p * 4 + k;
                uint8_t code = (j < N) ? ternary_code(i, j) : 1;
                packed |= (code & 0x3) << (2 * k);
            }
            Wp[i][p] = packed;
        }
    }
}

static void ternary_true_lut_gemv(void) {
    // Per x-tile: precompute lut_tile[256] once (1KB, L1-resident),
    // then scan ALL rows with a single array lookup — zero multiplications,
    // zero branches in the hot path.
    float lut_tile[256];

    for (int p = 0; p < NP; p++) {
        // Precompute: for each possible packed byte value, what is the
        // dot product with x[p*4 .. p*4+3]?
        const float *xp = &x[p * 4];
        for (int b = 0; b < 256; b++) {
            float s = 0.0f;
            for (int k = 0; k < 4; k++) {
                int w = dec2((b >> (2 * k)) & 0x3);
                s += (float)w * xp[k];   // only 4 muls, done once per (p,b) pair
            }
            lut_tile[b] = s;
        }
        // Hot inner loop: pure lookup, no decode, no multiply, no branch
        for (int i = 0; i < N; i++)
            y[i] += lut_tile[Wp[i][p]];  // stride-NP access on Wp column
    }
}

int main(void) {

    init_data();

    m5_work_begin(0, 0);
    ternary_true_lut_gemv();
    m5_work_end(0, 0);

    volatile float sink = 0.0f;
    for (int i = 0; i < N; i++) sink += y[i];
    printf("checksum=%f\n", sink);
    return 0;
}