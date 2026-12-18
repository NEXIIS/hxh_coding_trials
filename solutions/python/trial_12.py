# Trial 12: The Strongest Contender
# Read 5 numbers into a list/array. Define a function that takes the list and
# returns the largest value in it. Call it, then print exactly "Largest: "
# followed by the result.

# Your code goes below this line:
def find_largest(nums):
    largest = nums[0]
    for x in nums:
        if x > largest:
            largest = x
    return largest

nums = []
for i in range(5):
    nums.append(int(input()))
print('Largest:', find_largest(nums))