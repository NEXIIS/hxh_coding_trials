// Trial 7: The Apprentice's Formula
// Read a number. Define a method that returns its square. Call your
// method with the number you read, then print exactly (literally):
//   "Square: <result>"
// Example: input 7 -> "Square: 49"

import java.util.Scanner;

public class Trial07 {
    public static int square(int x) {
        return x * x;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        System.out.println("Square: " + square(n));
    }
}