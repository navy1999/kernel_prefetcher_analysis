#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <sys/mman.h>

#ifndef N
#define N 512
#endif

#ifndef TILE
#define TILE 32
#endif

#define NP ((N + 3) / 4)

#ifdef GEM5
#include "gem5/m5ops.h"
#else
#define m5_work_begin(a, b)
#define m5_work_end(a, b)
#endif

static uint8_t Wp[N][NP] __attribute__((aligned(64)));
static float x[N] __attribute__((aligned(64)));
static float y[N] __attribute__((aligned(64)));
static float lut[256][4] __attribute__((aligned(64)));

static inline uint8_t ternary_code(int i, int j) {
    uint32_t v = (uint32_t)(i * 1315423911u + j * 2654435761u + 12345u);
    return (uint8_t)(v % 3);
}

static void init_lut(void) {
    for (int b = 0; b < 256; b++) {
        for (int k = 0; k < 4; k++) {
            uint8_t code = (b >> (2 * k)) & 0x3;
            float val = 0.0f;
            if (code == 0) val = -1.0f;
            else if (code == 1) val = 0.0f;
            else if (code == 2) val = 1.0f;
            lut[b][k] = val;
        }
    }
}

static void init_data(void) {
    init_lut();

    for (int i = 0; i < N; i++) {
        x[i] = (float)((i % 17) - 8) * 0.125f;
        y[i] = 0.0f;
        for (int p = 0; p < NP; p++) {
            uint8_t packed = 0;
            for (int k = 0; k < 4; k++) {
                int j = p * 4 + k;
                uint8_t code = 1;
                if (j < N) code = ternary_code(i, j);
                packed |= (code & 0x3) << (2 * k);
            }
            Wp[i][p] = packed;
        }
    }
}

static inline float lut_dot4(uint8_t packed, const float *xp) {
    return lut[packed][0] * xp[0] +
           lut[packed][1] * xp[1] +
           lut[packed][2] * xp[2] +
           lut[packed][3] * xp[3];
}

static void ternary_lut_tiled_gemv(void) {
    for (int i = 0; i < N; i++) y[i] = 0.0f;

    for (int pp = 0; pp < NP; pp += TILE) {
        int pend = (pp + TILE < NP) ? (pp + TILE) : NP;
        for (int i = 0; i < N; i++) {
            float sum = y[i];
            for (int p = pp; p < pend; p++) {
                sum += lut_dot4(Wp[i][p], &x[p * 4]);
            }
            y[i] = sum;
        }
    }
}

int main(void) {

    init_data();

    m5_work_begin(0, 0);
    ternary_lut_tiled_gemv();
    m5_work_end(0, 0);

    volatile float sink = 0.0f;
    for (int i = 0; i < N; i++) sink += y[i];
    printf("checksum=%f\n", sink);
    return 0;
}