# Trial 10: The Roster
# Read 5 numbers, one per line, into a list/array. Then read one more number:
# an index (0-4). Print exactly "Value: " followed by whatever is at that index.

# Your code goes below this line:
nums = []
for i in range(5):
    nums.append(int(input()))
idx = int(input())
print('Value:', nums[idx])