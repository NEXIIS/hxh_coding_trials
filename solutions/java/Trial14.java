// Trial 14: The Impostor Test
// Read two words. Print exactly "Match" if they're identical (same
// letters, same case), or "No Match" otherwise.

import java.util.Scanner;

public class Trial14 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s1 = sc.next();
        String s2 = sc.next();
        System.out.println(s1.equals(s2) ? "Match" : "No Match");
    }
}