from pathlib import Path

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


# print(tree.pretty())

import operator

class D11Interpreter(Interpreter):
    def __init__(self, acc=0):
        super().__init__()
        self.acc_value = acc

    def assignment(self, tree):
        self.acc_value = self.visit(tree.children[0])
        return self.acc_value

    def acc(self, tree):
        return self.acc_value

    def integer(self, tree):
        return int(tree.children[0])

    def binary(self, tree, op):
        left, right, *cond = tree.children

        if cond and not self.visit(cond[0]):
            return self.acc_value

        return op(self.visit(left), self.visit(right))

    def plus(self, tree):
        return self.binary(tree, operator.add)

    def minus(self, tree):
        return self.binary(tree, operator.sub)

    def lt(self, tree):
        return self.binary(tree, operator.lt)

    def gt(self, tree):
        return self.binary(tree, operator.gt)
    
input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()

interpreter = D11Interpreter()
interpreter.acc_value = 2026

for line in lines:
    tree = parser.parse(line)
    interpreter.visit(tree)

print(interpreter.acc_value)    