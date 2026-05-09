// densemv.c
// Dense matrix-vector multiply.
// Input: 3D Laplacian with nx=8, ny=16, nz=8
// Compile using: gcc -O0 -ggdb3 -static -std=c99 densemv.c -o densemv.x86
// Make sure to update the simulation script to simulate the correct executable (densemv.x86) 

#include <stdlib.h>

static inline int idx3(int i, int j, int k, int nx, int ny)
{
    return (k * ny + j) * nx + i;
}

static void generate_laplacian_dense(double **A, int nx, int ny, int nz)
{
    const int n = nx * ny * nz;

    // Zero fill
    for (int r = 0; r < n; r++)
        for (int c = 0; c < n; c++)
            A[r][c] = 0.0;

    // 7-point stencil
    for (int k = 0; k < nz; k++)
        for (int j = 0; j < ny; j++)
            for (int i = 0; i < nx; i++)
            {
                int row = idx3(i, j, k, nx, ny);

                A[row][row] = 6.0;

                if (i > 0)      A[row][idx3(i - 1, j,     k, nx, ny)] = -1.0;
                if (i + 1 < nx) A[row][idx3(i + 1, j,     k, nx, ny)] = -1.0;
                if (j > 0)      A[row][idx3(i,     j - 1, k, nx, ny)] = -1.0;
                if (j + 1 < ny) A[row][idx3(i,     j + 1, k, nx, ny)] = -1.0;
                if (k > 0)      A[row][idx3(i,     j, k - 1, nx, ny)] = -1.0;
                if (k + 1 < nz) A[row][idx3(i,     j, k + 1, nx, ny)] = -1.0;
            }
}

static void dense_mv(double **A, const double *x, double *y, int n)
{
    for (int r = 0; r < n; r++)
    {
        double sum = 0.0;
        for (int c = 0; c < n; c++)
            sum += A[r][c] * x[c];
        y[r] = sum;
    }
}

int main(void)
{
    const int nx = 8, ny = 16, nz = 8;
    const int n  = nx * ny * nz;

    double **A = (double**)malloc((size_t)n * sizeof(double*));
    double *x  = (double*)malloc((size_t)n * sizeof(double));
    double *y  = (double*)malloc((size_t)n * sizeof(double));

    if (!A || !x || !y)
        return 1;

    // allocate each row
    for (int r = 0; r < n; r++)
    {
        A[r] = (double*)malloc((size_t)n * sizeof(double));
        if (!A[r])
            return 1;
    }

    generate_laplacian_dense(A, nx, ny, nz);

    for (int i = 0; i < n; i++)
        x[i] = (i & 1) ? 2.0 : 1.0;

    dense_mv(A, x, y, n);

    

    return 0;
}
