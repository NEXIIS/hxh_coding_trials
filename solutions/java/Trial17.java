// Trial 17: The Password Vault
// Read a password. Print exactly "Strong" if it's at least 8 characters
// long AND contains at least one digit (0-9); otherwise print exactly
// "Weak".

import java.util.Scanner;

public class Trial17 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String pw = sc.next();
        boolean hasDigit = false;
        for (int i = 0; i < pw.length(); i++) {
            char c = pw.charAt(i);
            if (c >= '0' && c <= '9') hasDigit = true;
        }
        if (pw.length() >= 8 && hasDigit) {
            System.out.println("Strong");
        } else {
            System.out.println("Weak");
        }
    }
}