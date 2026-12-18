// Trial 11: Tally of the Roster
// Read 5 numbers into array, sum using array's length, print "Total: " + sum.

#include <stdio.h>

int main() {
    int arr[5];
    int count = sizeof(arr) / sizeof(arr[0]);
    for (int i = 0; i < count; i++) {
        scanf("%d", &arr[i]);
    }
    int total = 0;
    for (int i = 0; i < count; i++) {
        total += arr[i];
    }
    printf("Total: %d\n", total);

    return 0;
}