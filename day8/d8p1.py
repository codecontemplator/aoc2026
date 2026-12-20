from pathlib import Path
import re

input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()

seed = re.match(r"^Seed: (.+)$", lines[0]).group(1)
password_start = int(re.match(r"^Password start: (\d+)$", lines[1]).group(1))
password_len = int(re.match(r"^Password length: (\d+)$", lines[2]).group(1))

password = seed
i = 1
while(len(password) < password_start + password_len):
    add = password[i-1:i-1+i] 
    password += add[::-1]
    print(i, password)
    i += 1

print(password[password_start-1:password_start-1+password_len])
