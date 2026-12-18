// Trial 8: The Twin Coefficients
// Read two numbers, define function returning product, print "Product: " + result.

#include <stdio.h>

int multiply(int a, int b) {
    return a * b;
}

int main() {
    int a, b;
    scanf("%d %d", &a, &b);
    printf("Product: %d\n", multiply(a, b));

    return 0;
}