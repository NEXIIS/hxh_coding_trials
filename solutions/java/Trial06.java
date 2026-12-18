// Trial 6: The Counting Trial
// Read n, then print exactly (literally):
//   "Total: <sum of every whole number from 1 to n>"
// Example: input 5 -> "Total: 15"   (1+2+3+4+5)

import java.util.Scanner;

public class Trial06 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int total = 0;
        for (int i = 1; i <= n; i++) {
            total += i;
        }
        System.out.println("Total: " + total);
    }
}