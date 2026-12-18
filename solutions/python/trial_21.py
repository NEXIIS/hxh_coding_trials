# Trial 21: The Triangle Formation
# Read a number n. Print a triangle of asterisks: n lines total, one asterisk on
# the first line, two on the second, and so on, with line i showing exactly i
# asterisks and nothing else, up through line n.

# Your code goes below this line:
n = int(input())
for i in range(1, n + 1):
    line = ''
    for j in range(i):
        line += '*'
    print(line)