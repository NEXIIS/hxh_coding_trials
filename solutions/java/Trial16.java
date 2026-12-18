// Trial 16: The Longest Name on the Roster
// Read 3 names. Define a method that takes the array of names and
// returns the longest one (by character count). Call it, then print
// exactly (literally):
//   "Longest: <name>"

import java.util.Scanner;

public class Trial16 {
    public static String findLongest(String[] names) {
        String longest = names[0];
        for (String name : names) {
            if (name.length() > longest.length()) {
                longest = name;
            }
        }
        return longest;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String[] names = new String[3];
        for (int i = 0; i < 3; i++) {
            names[i] = sc.next();
        }
        System.out.println("Longest: " + findLongest(names));
    }
}