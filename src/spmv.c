// spmv.c
// CSR generator + SpMV for 3D Laplacian on grid 8*16*8
// Input matrix stored as a CSR
// COMPILE using: gcc -O0 -ggdb3 -static -std=c99 spmv.c -o spmv.x86
//Make sure to update the simulation script to simulate the correct executable (spmv.x86) 

#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int n;
    int nnz;
    int *rowptr;
    int *colind;
    double *vals;
} CSR;

static inline int idx3(int i, int j, int k, int nx, int ny, int nz)
{
    (void)nz;
    return (k * ny + j) * nx + i;
}

static int count_nnz_laplacian_3d(int nx, int ny, int nz)
{
    int nnz = 0;
    for(int k = 0; k < nz; k++)
        for(int j = 0; j < ny; j++)
            for(int i = 0; i < nx; i++)
            {
                int c = 1; // diagonal
                if(i > 0) c++;
                if(i + 1 < nx) c++;
                if(j > 0) c++;
                if(j + 1 < ny) c++;
                if(k > 0) c++;
                if(k + 1 < nz) c++;
                nnz += c;
            }
    return nnz;
}

// CSR matrix for 3D 7-point Laplacian
static void generate_laplacian_csr(CSR *A, int nx, int ny, int nz)
{
    const int n   = nx * ny * nz;
    const int nnz = count_nnz_laplacian_3d(nx, ny, nz);

    A->n = n;
    A->nnz = nnz;
    A->rowptr = (int*)malloc((size_t)(n + 1) * sizeof(int));
    A->colind = (int*)malloc((size_t)nnz * sizeof(int));
    A->vals   = (double*)malloc((size_t)nnz * sizeof(double));

    if(!A->rowptr || !A->colind || !A->vals)
    {
        fprintf(stderr, "Allocation failed\n");
        exit(1);
    }

    int p = 0;
    A->rowptr[0] = 0;

    for(int k = 0; k < nz; k++)
        for(int j = 0; j < ny; j++)
            for(int i = 0; i < nx; i++)
            {
                const int row = idx3(i, j, k, nx, ny, nz);

                // diagonal
                A->colind[p] = row;
                A->vals[p]   = 6.0;
                p++;

                // neighbors
                if(i > 0)      { A->colind[p] = idx3(i-1, j,   k,   nx, ny, nz); A->vals[p] = -1.0; p++; }
                if(i + 1 < nx) { A->colind[p] = idx3(i+1, j,   k,   nx, ny, nz); A->vals[p] = -1.0; p++; }
                if(j > 0)      { A->colind[p] = idx3(i,   j-1, k,   nx, ny, nz); A->vals[p] = -1.0; p++; }
                if(j + 1 < ny) { A->colind[p] = idx3(i,   j+1, k,   nx, ny, nz); A->vals[p] = -1.0; p++; }
                if(k > 0)      { A->colind[p] = idx3(i,   j,   k-1, nx, ny, nz); A->vals[p] = -1.0; p++; }
                if(k + 1 < nz) { A->colind[p] = idx3(i,   j,   k+1, nx, ny, nz); A->vals[p] = -1.0; p++; }

                A->rowptr[row + 1] = p;
            }

    if(p != nnz)
    {
        fprintf(stderr, "nnz mismatch (p=%d nnz=%d)\n", p, nnz);
        exit(1);
    }
}

//SpMV
static void csr_spmv(const CSR *A, const double *x, double *y)
{
    for(int r = 0; r < A->n; r++)
    {
        double sum = 0.0;
        const int start = A->rowptr[r];
        const int end   = A->rowptr[r + 1];
        for(int q = start; q < end; q++)
            sum += A->vals[q] * x[A->colind[q]];
        y[r] = sum;
    }
}


int main(void)
{
    const int nx = 8, ny = 16, nz = 8;
    CSR A;
    generate_laplacian_csr(&A, nx, ny, nz);

    double *x = (double*)malloc((size_t)A.n * sizeof(double));
    double *y = (double*)malloc((size_t)A.n * sizeof(double));
    if(!x || !y)
    {
        fprintf(stderr, "Allocation failed\n");
        return 1;
    }

    for(int i = 0; i < A.n; i++)
        x[i] = (i % 2 == 0) ? 1.0 : 2.0;

    csr_spmv(&A, x, y);

    double checksum = 0.0;
    for(int i = 0; i < A.n; i++)
        checksum += y[i];

    //printf("CSR SpMV done: n=%d nnz=%d checksum=%.6f\n", A.n, A.nnz, checksum);
    //for(int i = 0; i < 16 && i < A.n; i++)
    //    printf("y[%d]=%.6f\n", i, y[i]);

    //free(x);
    //free(y);
    //free_csr(&A);
    return 0;
}

