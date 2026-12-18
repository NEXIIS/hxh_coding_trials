// Trial 4: The Gatekeeper's Riddle
// Read one integer. Print exactly "Even" if it's even, "Odd" if it's odd.

import java.util.Scanner;

public class Trial04 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        if (n % 2 == 0) {
            System.out.println("Even");
        } else {
            System.out.println("Odd");
        }
    }
}