import re

#input = "[9] [*9] [/2] [1->9] [oct] [bksp]"
input = "[1->9] [7] [9] [*5] [bksp] [*9] [oct] [/3] [0->4]"

buttons = [
    r"\[(?P<A>\d+)\]", 
    r"\[\*(?P<A>\d+)\]", 
    r"\[/(?P<A>\d+)\]", 
    r"\[(?P<A>\d+)->(?P<B>\d+)\]", 
    r"\[oct\]", 
    r"\[bksp\]"
]

def parse(button):
    for i, pattern in enumerate(buttons):
        m = re.fullmatch(pattern, button)
        if m:
            return i, m.groupdict()
    raise ValueError(f"Invalid button: {button}")

operations = [parse(token) for token in input.split()] # [{"A": "3"}, {"A": "11"}, {"A": "7"}, {"A": "1", "B": "8"}, {"A": "8"}, {"A": "0"}]

def apply(op, current):
    """
    [A]: When pressed, appends A to the displayed value. (If the displayed value was 0, it is replaced with A instead.) So, if the screen currently shows 0, pushing [3] once would change the value to 3, and pushing it a second time would change the value to 33.
    [*A]: When pressed, multiplies the displayed value by A. If the screen currently shows 0, pushing [*11] once would leave the value as 0; if the screen currently shows 123, pushing [*11] would change the value to 1353.
    [/A]: When pressed, divides the displayed value by A, rounded down. If the screen currently shows 118, pushing [/7] would change the value to 16; pushing [/7] again would change the value to 2.
    [A->B]: When pressed, replaces all instances of A in the displayed value with B. If the screen currently shows 101, pushing [1->8] would change the value to 808. If the screen currently shows 0, pushing [0->8] would change the value to 8.
    [oct]: When pressed, replaces the displayed value with the digits of its octal representation. If the screen currently shows 123, pushing [oct] would change the value to 173; pushing [oct] a second time would change the value to 255.
    [bksp]: When pressed, removes the rightmost digit of the displayed value. (If the displayed value only had one digit, the value becomes 0 instead.) If the screen currently shows 26, pushing [bksp] would change the value to 2; pushing [bksp] a second time would change the value to 0, and pushing [bksp] again would leave the value as 0.
    """ 
    i, args = op
    if i == 0:
        return int(str(current) + args["A"])
    elif i == 1:
        return current * int(args["A"])
    elif i == 2:
        return current // int(args["A"])
    elif i == 3:
        return int(str(current).replace(args["A"], args["B"]))
    elif i == 4:
        return int(oct(current)[2:])
    elif i == 5:
        return current // 10
    else:
        raise ValueError(f"Unsupported operation: {op}")

def search(current, depth):
    values = {current}

    if depth < 3:
        for op in operations:
            values.update(search(apply(op, current), depth + 1))

    return values

print(sum(search(0, 0)))
