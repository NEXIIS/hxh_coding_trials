// Trial 22: Skipping the Unfit
// Read 6 numbers, sum only multiples of 3.

#include <stdio.h>

int main() {
    int total = 0;
    for (int i = 0; i < 6; i++) {
        int n;
        scanf("%d", &n);
        if (n % 3 != 0) continue;
        total += n;
    }
    printf("Sum: %d\n", total);

    return 0;
}