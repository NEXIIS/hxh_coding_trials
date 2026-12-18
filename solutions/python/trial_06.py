# Trial 6: The Counting Trial
# Count from 1 to n and keep a running total. Read n, then print exactly
# "Total: " followed by the sum of every whole number from 1 to n.

# Your code goes below this line:
n = int(input())
total = 0
for i in range(1, n + 1):
    total += i
print('Total:', total)