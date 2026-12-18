// Trial 9: The Reusable Ledger
// Same total as Trial 6 -- sum every whole number from 1 to n -- but this
// time your loop lives inside a method that returns the answer, instead
// of printing it directly. Read n, call your method, then print exactly:
//   "Total: <result>"
// Example: input 5 -> "Total: 15"

import java.util.Scanner;

public class Trial09 {
    public static int sumTo(int n) {
        int total = 0;
        for (int i = 1; i <= n; i++) {
            total += i;
        }
        return total;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        System.out.println("Total: " + sumTo(n));
    }
}