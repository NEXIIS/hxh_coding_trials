// Trial 8: The Twin Coefficients
// Read two numbers. Define a method that takes two numbers and returns
// their product. Call it with the numbers you read, then print exactly:
//   "Product: <result>"
// Example: input 3 then 4 -> "Product: 12"

import java.util.Scanner;

public class Trial08 {
    public static int multiply(int a, int b) {
        return a * b;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int a = sc.nextInt();
        int b = sc.nextInt();
        System.out.println("Product: " + multiply(a, b));
    }
}