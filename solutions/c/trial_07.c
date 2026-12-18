// Trial 7: The Apprentice's Formula
// Read a number, define a function that returns its square, call it, and print "Square: " + result.

#include <stdio.h>

int square(int x) {
    return x * x;
}

int main() {
    // Your code goes below this line:
    int n;
    scanf("%d", &n);
    printf("Square: %d\n", square(n));

    return 0;
}