# Trial 11: Tally of the Roster
# Read 5 numbers into a list/array. Without hardcoding the count 5 again
# anywhere in your summing logic, use the array's own length to add them all up.
# Print exactly "Total: " followed by the sum.

# Your code goes below this line:
nums = []
for i in range(5):
    nums.append(int(input()))
total = 0
for i in range(len(nums)):
    total += nums[i]
print('Total:', total)