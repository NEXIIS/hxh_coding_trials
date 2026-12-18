// Trial 11: Tally of the Roster
// Read 5 numbers into an array. Without hardcoding the count 5 again
// anywhere in your summing logic, use the array's own .length to add
// them all up. Print exactly (literally):
//   "Total: <sum>"

import java.util.Scanner;

public class Trial11 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int[] arr = new int[5];
        for (int i = 0; i < arr.length; i++) {
            arr[i] = sc.nextInt();
        }
        int total = 0;
        for (int i = 0; i < arr.length; i++) {
            total += arr[i];
        }
        System.out.println("Total: " + total);
    }
}