from math import prod
from pathlib import Path
from typing import Counter


#def read_input() -> list[str]:
input_path = Path(__file__).with_name("input.txt")
ids = map(int, input_path.read_text().splitlines())
counter = Counter(ids)
result = prod(value for value, _ in counter.most_common(3))

print(result)
