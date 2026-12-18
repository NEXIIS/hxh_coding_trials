// Trial 14: The Impostor Test
// Read two words, print "Match" if identical, "No Match" otherwise.

#include <stdio.h>
#include <string.h>

int main() {
    char s1[100], s2[100];
    scanf("%s %s", s1, s2);
    if (strcmp(s1, s2) == 0) {
        printf("Match\n");
    } else {
        printf("No Match\n");
    }

    return 0;
}