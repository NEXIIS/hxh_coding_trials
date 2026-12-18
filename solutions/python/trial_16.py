# Trial 16: The Longest Name on the Roster
# Read 3 names. Define a function that takes the list of names and returns the
# longest one (by character count). Call it, then print exactly "Longest: "
# followed by that name.

# Your code goes below this line:
def find_longest(names):
    longest = names[0]
    for name in names:
        if len(name) > len(longest):
            longest = name
    return longest

names = []
for i in range(3):
    names.append(input().strip())
print('Longest:', find_longest(names))