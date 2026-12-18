// Trial 21: The Triangle Formation
// Read a number n. Print a triangle of asterisks: n lines total, one
// asterisk on the first line, two on the second, and so on, with line i
// showing exactly i asterisks and nothing else, up through line n.
// Example: input 3 ->
//   *
//   **
//   ***

import java.util.Scanner;

public class Trial21 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        for (int i = 1; i <= n; i++) {
            for (int j = 0; j < i; j++) {
                System.out.print("*");
            }
            System.out.println();
        }
    }
}