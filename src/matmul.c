// matmul.c
// Dense matrix-matrix multiplication (C = A * B)
// Pure strided access with data reuse — ideal for stride prefetcher
// Compile: gcc -O0 -ggdb3 -static -std=c99 matmul.c -o matmul86
//
// Matrix size kept small for manageable gem5 simulation time.
// N=64 gives 64*64*64 = 262144 multiply-accumulate ops, enough to
// exercise the cache hierarchy without multi-hour simulations.

#include <stdlib.h>

#define N 64

static double A[N][N];
static double B[N][N];
static double C[N][N];

static void init_matrices(void)
{
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            A[i][j] = (double)((i * N + j) % 97) * 0.01;
            B[i][j] = (double)((j * N + i + 13) % 89) * 0.01;
            C[i][j] = 0.0;
        }
}

// Standard ijk loop order: A accessed row-wise (stride-1),
// B accessed column-wise (stride-N), C accumulated.
static void matmul_ijk(void)
{
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            double sum = 0.0;
            for (int k = 0; k < N; k++)
                sum += A[i][k] * B[k][j];
            C[i][j] = sum;
        }
}

int main(void)
{
    init_matrices();
    matmul_ijk();

    // Consume result to prevent dead-code elimination
    volatile double checksum = 0.0;
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            checksum += C[i][j];

    return 0;
}
