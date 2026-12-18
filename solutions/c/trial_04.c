// Trial 4: The Gatekeeper's Riddle
// Read one integer. Print exactly "Even" if it's even, "Odd" if it's odd.

#include <stdio.h>

int main() {
    // Your code goes below this line:
    int n;
    scanf("%d", &n);
    if (n % 2 == 0) {
        printf("Even\n");
    } else {
        printf("Odd\n");
    }

    return 0;
}