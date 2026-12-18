// Trial 20: The Unknown Count
// Read numbers until 0, print count of numbers before 0.

#include <stdio.h>

int main() {
    int count = 0;
    int n;
    scanf("%d", &n);
    while (n != 0) {
        count++;
        scanf("%d", &n);
    }
    printf("Count: %d\n", count);

    return 0;
}