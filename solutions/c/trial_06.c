// Trial 6: The Counting Trial
// Count from 1 to n and keep a running total. Read n, then print exactly "Total: " followed by the sum.

#include <stdio.h>

int main() {
    // Your code goes below this line:
    int n;
    scanf("%d", &n);
    int total = 0;
    for (int i = 1; i <= n; i++) {
        total += i;
    }
    printf("Total: %d\n", total);

    return 0;
}