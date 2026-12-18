// Trial 19: The Final Exam
// Read 3 applicants: for each, read their name, then their score. An
// applicant passes with a score of 60 or above. Define a method that
// takes the scores and returns how many passed. Print each applicant as
// exactly "<name>: PASS" or "<name>: FAIL" (one per line, in the order
// you read them), then a final line, exactly:
//   "Passed: <count>/3"

import java.util.Scanner;

public class Trial19 {
    public static int countPassed(int[] scores) {
        int count = 0;
        for (int score : scores) {
            if (score >= 60) count++;
        }
        return count;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String[] names = new String[3];
        int[] scores = new int[3];
        for (int i = 0; i < 3; i++) {
            names[i] = sc.next();
            scores[i] = sc.nextInt();
        }
        for (int i = 0; i < 3; i++) {
            System.out.println(names[i] + ": " + (scores[i] >= 60 ? "PASS" : "FAIL"));
        }
        System.out.println("Passed: " + countPassed(scores) + "/3");
    }
}