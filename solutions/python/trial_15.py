# Trial 15: Counting the Nen Aura
# Read a word and then a single character. Define a function that takes the word
# and the character and returns how many times that character appears in the
# word (case-sensitive). Call it, then print exactly "Count: " followed by the
# result.

# Your code goes below this line:
def count_char(word, ch):
    total = 0
    for c in word:
        if c == ch:
            total += 1
    return total

word = input().strip()
ch = input().strip()
print('Count:', count_char(word, ch))