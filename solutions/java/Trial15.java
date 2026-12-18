// Trial 15: Counting the Nen Aura
// Read a word and then a single character. Define a method that takes
// the word and the character and returns how many times that character
// appears in the word (case-sensitive). Call it, then print exactly:
//   "Count: <result>"

import java.util.Scanner;

public class Trial15 {
    public static int countChar(String word, char ch) {
        int total = 0;
        for (int i = 0; i < word.length(); i++) {
            if (word.charAt(i) == ch) total++;
        }
        return total;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String w = sc.next();
        char ch = sc.next().charAt(0);
        System.out.println("Count: " + countChar(w, ch));
    }
}