// Trial 10: The Roster
// Read 5 numbers (one per line) into an array. Then read one more number:
// an index (0-4). Print exactly (literally):
//   "Value: <the number at that index>"
// Example: numbers 10,20,30,40,50 and index 2 -> "Value: 30"

import java.util.Scanner;

public class Trial10 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int[] arr = new int[5];
        for (int i = 0; i < 5; i++) {
            arr[i] = sc.nextInt();
        }
        int idx = sc.nextInt();
        System.out.println("Value: " + arr[idx]);
    }
}