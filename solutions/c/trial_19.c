// Trial 19: The Final Exam
// Read 3 applicants (name, score), print PASS/FAIL each, then final Passed count.

#include <stdio.h>

int count_passed(int s[]) {
    int c = 0;
    for (int i = 0; i < 3; i++) {
        if (s[i] >= 60) c++;
    }
    return c;
}

int main() {
    char names[3][50];
    int scores[3];
    for (int i = 0; i < 3; i++) {
        scanf("%s %d", names[i], &scores[i]);
    }
    for (int i = 0; i < 3; i++) {
        printf("%s: %s\n", names[i], scores[i] >= 60 ? "PASS" : "FAIL");
    }
    printf("Passed: %d/3\n", count_passed(scores));

    return 0;
}