// Trial 5: The Examiner's Verdict
// Read a score (0-100). Print "Excellent" if >= 90, "Pass" if >= 60,
// otherwise "Fail".

import java.util.Scanner;

public class Trial05 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        if (n >= 90) {
            System.out.println("Excellent");
        } else if (n >= 60) {
            System.out.println("Pass");
        } else {
            System.out.println("Fail");
        }
    }
}