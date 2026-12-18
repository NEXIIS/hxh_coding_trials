# Trial 22: Skipping the Unfit
# Read 6 numbers, one per line. Add up only the ones that are multiples of 3,
# skipping the rest without stopping the count early, then print exactly "Sum: "
# followed by the total.

# Your code goes below this line:
total = 0
for i in range(6):
    n = int(input())
    if n % 3 != 0:
        continue
    total += n
print('Sum:', total)