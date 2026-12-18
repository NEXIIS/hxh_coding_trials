# Trial 18: Counting the Passing Grades
# Read 5 numbers into a list. Define a function that takes the list and returns
# how many of them are even. Call it, then print exactly "Even count: " followed
# by the result.

# Your code goes below this line:
def count_evens(nums):
    count = 0
    for n in nums:
        if n % 2 == 0:
            count += 1
    return count

nums = []
for i in range(5):
    nums.append(int(input()))
print('Even count:', count_evens(nums))