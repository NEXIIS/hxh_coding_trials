# Trial 17: The Password Vault
# Read a password. Print exactly "Strong" if it's at least 8 characters long AND
# contains at least one digit (0-9); otherwise print exactly "Weak".

# Your code goes below this line:
pw = input().strip()

has_digit = False
for c in pw:
    if '0' <= c <= '9':
        has_digit = True

if len(pw) >= 8 and has_digit:
    print('Strong')
else:
    print('Weak')