// Trial 16: The Longest Name on the Roster
// Read 3 names, find the longest one, print "Longest: " + name.

#include <stdio.h>
#include <string.h>

int find_longest_idx(char names[][50]) {
    int idx = 0;
    for (int i = 1; i < 3; i++) {
        if (strlen(names[i]) > strlen(names[idx])) idx = i;
    }
    return idx;
}

int main() {
    char names[3][50];
    for (int i = 0; i < 3; i++) {
        scanf("%s", names[i]);
    }
    printf("Longest: %s\n", names[find_longest_idx(names)]);

    return 0;
}