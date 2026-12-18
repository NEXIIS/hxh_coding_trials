// Trial 9: The Reusable Ledger
// Sum 1 to n in a function, return the result, print "Total: " + returned value.

#include <stdio.h>

int sum_to(int n) {
    int total = 0;
    for (int i = 1; i <= n; i++) {
        total += i;
    }
    return total;
}

int main() {
    int n;
    scanf("%d", &n);
    printf("Total: %d\n", sum_to(n));

    return 0;
}