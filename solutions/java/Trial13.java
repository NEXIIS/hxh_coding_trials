// Trial 13: Measuring the Name
// Read a single word (a name). Print exactly (literally):
//   "Length: <number of characters>"
// Example: "Killua" -> "Length: 6"

import java.util.Scanner;

public class Trial13 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String s = sc.next();
        System.out.println("Length: " + s.length());
    }
}