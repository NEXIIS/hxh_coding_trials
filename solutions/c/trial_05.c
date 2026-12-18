// Trial 5: The Examiner's Verdict
// Read a score from 0-100. Print exactly "Excellent" for 90 or above, "Pass" for 60 or above, or "Fail" otherwise.

#include <stdio.h>

int main() {
    // Your code goes below this line:
    int n;
    scanf("%d", &n);
    if (n >= 90) {
        printf("Excellent\n");
    } else if (n >= 60) {
        printf("Pass\n");
    } else {
        printf("Fail\n");
    }

    return 0;
}