from pathlib import Path


def test(sublen, str):
    pairs = [(i % sublen, ch) for i, ch in enumerate(str)]
    groups = {}
    for key, char in pairs:
        if char != '?':
            groups.setdefault(key, set()).add(char)
    has_multiple = any(len(chars) > 1 for chars in groups.values())
    if has_multiple:
        return None    
    return "".join(next(iter(groups.get(i, ())), "_") for i in range(sublen))

def solve(str):
    for i in range(len(str)):
        match test(i+1, str):
            case None:
                continue
            case value:
                return value
    raise RuntimeError("No valid substring found")

examples = [
    "rgbrgbrgbr",
    "?rv",
    "o??v???y",
    "??bg?v??",
    "??b?????",
    "???",
]

#strings = examples

input_path = Path(__file__).with_name("input.txt")
strings = input_path.read_text().splitlines()

result = sum(len(solve(str)) for str in strings)
print(result)
