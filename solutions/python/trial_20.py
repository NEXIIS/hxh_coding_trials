# Trial 20: The Unknown Count
# The gate stays open until someone enters a 0 -- there's no telling in advance
# how many will come through. Read whole numbers, one per line, until you read
# a 0 (the 0 itself doesn't count). Print exactly "Count: " followed by how many
# numbers came in before it.

# Your code goes below this line:
count = 0
n = int(input())
while n != 0:
    count += 1
    n = int(input())
print('Count:', count)