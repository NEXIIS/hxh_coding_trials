// Trial 20: The Unknown Count
// Read whole numbers, one per line, until you read a 0 (the 0 itself
// doesn't count). Print exactly (literally):
//   "Count: <how many numbers came in before the 0>"
// Example: input 5, 3, 8, 0 -> "Count: 3"

import java.util.Scanner;

public class Trial20 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int count = 0;
        int n = sc.nextInt();
        while (n != 0) {
            count++;
            n = sc.nextInt();
        }
        System.out.println("Count: " + count);
    }
}