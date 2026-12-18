// Trial 22: Skipping the Unfit
// Read 6 numbers, one per line. Add up only the ones that are multiples
// of 3, skipping the rest without stopping the count early, then print
// exactly (literally):
//   "Sum: <total of just the multiples of 3>"
// Example: input 1, 2, 3, 4, 5, 6 -> "Sum: 9"   (3 + 6)

import java.util.Scanner;

public class Trial22 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int total = 0;
        for (int i = 0; i < 6; i++) {
            int n = sc.nextInt();
            if (n % 3 != 0) continue;
            total += n;
        }
        System.out.println("Sum: " + total);
    }
}