// Trial 10: The Roster
// Read 5 numbers into array, read index, print value at that index.

#include <stdio.h>

int main() {
    int arr[5];
    for (int i = 0; i < 5; i++) {
        scanf("%d", &arr[i]);
    }
    int idx;
    scanf("%d", &idx);
    printf("Value: %d\n", arr[idx]);

    return 0;
}