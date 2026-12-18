// Trial 3: Numbers Test
// Read one integer from input, double it, and print exactly (literally):
//   "Double: <result>"
// Example: input 5 -> "Double: 10"   input -3 -> "Double: -6"
// The word "Double" is part of the required output, not just a description.

import java.util.Scanner;

public class Trial03 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        System.out.println("Double: " + (n * 2));
    }
}