// Trial 18: Counting the Passing Grades
// Read 5 numbers into an array. Define a method that takes the array and
// returns how many of them are even. Call it, then print exactly
// (literally):
//   "Even count: <result>"

import java.util.Scanner;

public class Trial18 {
    public static int countEvens(int[] nums) {
        int total = 0;
        for (int n : nums) {
            if (n % 2 == 0) total++;
        }
        return total;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int[] arr = new int[5];
        for (int i = 0; i < 5; i++) {
            arr[i] = sc.nextInt();
        }
        System.out.println("Even count: " + countEvens(arr));
    }
}