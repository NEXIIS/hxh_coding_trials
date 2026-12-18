// Trial 12: The Strongest Contender
// Read 5 numbers into an array. Define a method that takes the array and
// returns the largest value in it. Call it, then print exactly
// (literally):
//   "Largest: <result>"

import java.util.Scanner;

public class Trial12 {
    public static int findLargest(int[] nums) {
        int largest = nums[0];
        for (int i = 1; i < nums.length; i++) {
            if (nums[i] > largest) largest = nums[i];
        }
        return largest;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int[] arr = new int[5];
        for (int i = 0; i < arr.length; i++) {
            arr[i] = sc.nextInt();
        }
        System.out.println("Largest: " + findLargest(arr));
    }
}