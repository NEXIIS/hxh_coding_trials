# Trial 19: The Final Exam
# The last trial. Read 3 applicants: for each, read their name, then their
# score. An applicant passes with a score of 60 or above. Define a function
# that takes the scores and returns how many passed. Print each applicant as
# exactly "<name>: PASS" or "<name>: FAIL" (one per line, in the order you
# read them), then a final line, exactly: "Passed: <count>/3".

# Your code goes below this line:
def count_passed(scores):
    count = 0
    for s in scores:
        if s >= 60:
            count += 1
    return count

names = []
scores = []
for i in range(3):
    names.append(input().strip())
    scores.append(int(input()))

for i in range(3):
    if scores[i] >= 60:
        print(f'{names[i]}: PASS')
    else:
        print(f'{names[i]}: FAIL')

print(f'Passed: {count_passed(scores)}/3')