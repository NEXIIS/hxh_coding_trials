// Trial 17: The Password Vault
// Read password, check if >= 8 chars AND contains digit, print "Strong" or "Weak".

#include <stdio.h>
#include <string.h>

int main() {
    char pw[100];
    scanf("%s", pw);
    int has_digit = 0;
    for (int i = 0; i < strlen(pw); i++) {
        if (pw[i] >= '0' && pw[i] <= '9') has_digit = 1;
    }
    if (strlen(pw) >= 8 && has_digit) {
        printf("Strong\n");
    } else {
        printf("Weak\n");
    }

    return 0;
}