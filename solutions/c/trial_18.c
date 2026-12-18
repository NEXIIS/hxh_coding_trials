// Trial 18: Counting the Passing Grades
// Read 5 numbers, count evens in a function, print "Even count: " + result.

#include <stdio.h>

int count_evens(int nums[], int count) {
    int total = 0;
    for (int i = 0; i < count; i++) {
        if (nums[i] % 2 == 0) total++;
    }
    return total;
}

int main() {
    int arr[5];
    for (int i = 0; i < 5; i++) {
        scanf("%d", &arr[i]);
    }
    printf("Even count: %d\n", count_evens(arr, 5));

    return 0;
}