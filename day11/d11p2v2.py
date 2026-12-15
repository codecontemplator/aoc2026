import operator
from pathlib import Path
from functools import cache

from lark import Lark
from lark.visitors import Interpreter

grammar = """
    assignment: "acc" "=" expr

    ?expr: operand
         | operand "+" operand cond? -> plus
         | operand "-" operand cond? -> minus

    ?operand: "acc"       -> acc
            | SIGNED_INT  -> integer

    ?cond: "if" bool_expr

    bool_expr: operand "<" operand -> lt
             | operand ">" operand -> gt

    %import common.SIGNED_INT
    %import common.WS
    %ignore WS
"""

parser = Lark(grammar, start="assignment", parser="lalr")

def lift(h, a, b, predicate):
    if a not in (-1, 1):
        raise ValueError(f"Unsupported coefficient: {a}")    

    @cache    
    def counting(y):
        x = a * (y - b)

        unchanged = h(y) if not predicate(y) else 0
        transformed = h(x) if predicate(x) else 0

        return unchanged + transformed

    return counting

class CountingInterpreter(Interpreter):
    def __init__(self):
        super().__init__()
        self.h = lambda x: 1

    def assignment(self, tree):
        a, b, predicate = self.visit(tree.children[0])
        self.h = lift(self.h, a, b, predicate)

    def acc(self, tree):
        return 1, 0

    def integer(self, tree):
        return 0, int(tree.children[0])

    def plus(self, tree):
        return self._binary(tree, operator.add)

    def minus(self, tree):
        return self._binary(tree, operator.sub)

    def lt(self, tree):
        return self._comparison(tree, operator.lt)

    def gt(self, tree):
        return self._comparison(tree, operator.gt)

    def _binary(self, tree, op):
        left, right, *cond = tree.children

        a1, b1 = self.visit(left)
        a2, b2 = self.visit(right)

        a = op(a1, a2)
        b = op(b1, b2)

        predicate = self.visit(cond[0]) if cond else lambda x: True

        return a, b, predicate

    def _comparison(self, tree, op):
        left, right = tree.children

        a1, b1 = self.visit(left)
        a2, b2 = self.visit(right)

        return lambda x: op(a1*x + b1, a2*x + b2)
    
input_path = Path(__file__).with_name("input_sample.txt")
lines = input_path.read_text().splitlines()

interpreter = CountingInterpreter()

for line in lines:
    interpreter.visit(parser.parse(line))

print(interpreter.h(2026))

# too slow but elegant