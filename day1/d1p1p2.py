from math import prod
from pathlib import Path
from typing import Counter

input_path = Path(__file__).with_name("input.txt")
ids = map(int, input_path.read_text().splitlines())
counter = Counter(ids)

result1 = prod(value for value, _ in counter.most_common(3))
result2 = prod(sorted(counter, key=counter.get)[:3])

print(result1)
print(result2)
