// Trial 15: Counting the Nen Aura
// Read word and character, count occurrences, print "Count: " + result.

#include <stdio.h>
#include <string.h>

int count_char(char word[], char ch) {
    int total = 0;
    for (int i = 0; i < strlen(word); i++) {
        if (word[i] == ch) total++;
    }
    return total;
}

int main() {
    char word[100];
    char ch;
    scanf("%s %c", word, &ch);
    printf("Count: %d\n", count_char(word, ch));

    return 0;
}