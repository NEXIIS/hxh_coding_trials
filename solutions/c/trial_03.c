// Trial 3: Numbers Test
// Read one integer from input, double it, and print exactly (literally):
//   "Double: <result>"
// Example: input 5 -> "Double: 10"   input -3 -> "Double: -6"
// The word "Double" is part of the required output, not just a description.

#include <stdio.h>

int main() {
    // Your code goes below this line:
    int n;
    scanf("%d", &n);
    printf("Double: %d\n", n * 2);

    return 0;
}