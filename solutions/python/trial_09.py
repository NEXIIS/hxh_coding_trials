# Trial 9: The Reusable Ledger
# Same total as Trial 6 -- sum every whole number from 1 to n -- but this time
# the loop lives inside a function that returns the answer, instead of printing
# it directly. Read n, call your function, then print exactly "Total: " followed
# by what it returned.

# Your code goes below this line:
def sum_to(n):
    total = 0
    for i in range(1, n + 1):
        total += i
    return total

n = int(input())
print('Total:', sum_to(n))