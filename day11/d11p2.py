import operator
from pathlib import Path

from lark import Lark
from lark.visitors import Interpreter
import z3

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

class D11Interpreter(Interpreter):
    def __init__(self):
        super().__init__()
        self.solver = z3.Solver()
        self.acc_var = z3.Int("acc")
        self.init_acc_var = self.acc_var

    def assignment(self, tree):
        expr = self.visit(tree.children[0])
        self.acc_var = z3.FreshInt("acc")
        self.solver.add(self.acc_var == expr)

    def acc(self, tree):
        return self.acc_var

    def integer(self, tree):
        return z3.IntVal(int(tree.children[0]))

    def plus(self, tree):
        return self._binary(tree, operator.add)

    def minus(self, tree):
        return self._binary(tree, operator.sub)

    def lt(self, tree):
        return self._binary(tree, operator.lt)

    def gt(self, tree):
        return self._binary(tree, operator.gt)

    def _binary(self, tree, op):
        left, right, *cond = tree.children

        result = op(self.visit(left), self.visit(right))

        if cond:
            return z3.If(self.visit(cond[0]), result, self.acc_var)

        return result
    
    def solve(self, output_val):
        self.solver.add(self.acc_var == output_val)
        count = 0
        values = []
        while True:
            status = self.solver.check()
            if status == z3.unsat:
                print(sorted(values))
                return count
            if status == z3.unknown:
                raise RuntimeError(self.solver.reason_unknown())            
            model = self.solver.model()
            value = model.eval(self.init_acc_var, model_completion=True)
            print(value)
            values.append(value.as_long())
            self.solver.add(self.init_acc_var != value)
            count += 1

input_path = Path(__file__).with_name("input.txt")
lines = input_path.read_text().splitlines()

interpreter = D11Interpreter()

for line in lines:
    tree = parser.parse(line)
    interpreter.visit(tree)

print(interpreter.solve(2026))

# too slow...