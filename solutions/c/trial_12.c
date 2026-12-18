// Trial 12: The Strongest Contender
// Read 5 numbers into array, define function to find largest, print "Largest: " + result.

#include <stdio.h>

int find_largest(int nums[], int count) {
    int largest = nums[0];
    for (int i = 1; i < count; i++) {
        if (nums[i] > largest) largest = nums[i];
    }
    return largest;
}

int main() {
    int arr[5];
    int count = sizeof(arr) / sizeof(arr[0]);
    for (int i = 0; i < count; i++) {
        scanf("%d", &arr[i]);
    }
    printf("Largest: %d\n", find_largest(arr, count));

    return 0;
}