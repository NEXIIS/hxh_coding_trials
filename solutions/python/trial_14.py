# Trial 14: The Impostor Test
# Read two words. Print exactly "Match" if they're identical (same letters,
# same case), or "No Match" otherwise.

# Your code goes below this line:
word1 = input().strip()
word2 = input().strip()
if word1 == word2:
    print('Match')
else:
    print('No Match')