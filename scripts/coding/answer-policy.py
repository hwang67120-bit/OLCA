"""Allow data operations in the task function, before importing any answer code."""
import ast
import builtins
import sys
from pathlib import Path

NODES = (
    ast.Return, ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Expr, ast.Pass, ast.Break,
    ast.Continue, ast.If, ast.For, ast.While, ast.Delete, ast.Assert, ast.Name, ast.Constant,
    ast.List, ast.Tuple, ast.Set, ast.Dict, ast.Subscript, ast.Slice, ast.Starred, ast.BinOp,
    ast.BoolOp, ast.UnaryOp, ast.Compare, ast.IfExp, ast.Call, ast.Attribute, ast.keyword,
    ast.FunctionDef, ast.Lambda, ast.arguments, ast.arg, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.comprehension,
    ast.expr_context, ast.operator, ast.boolop, ast.unaryop, ast.cmpop,
)
FUNCTIONS = set("int bool list tuple dict set frozenset sorted reversed len sum min max abs all any "
                "enumerate range zip iter next isinstance str float round".split())
METHODS = set("add append extend insert remove pop clear copy update count index sort reverse "
              "discard union intersection difference items keys values get setdefault fromkeys".split())


def check(node, functions):
    if not isinstance(node, NODES):
        raise ValueError(type(node).__name__)
    if isinstance(node, ast.FunctionDef) and node.decorator_list:
        raise ValueError("function decorator")
    if isinstance(node, ast.Name):
        if node.id.startswith("_") or (node.id in vars(builtins) and node.id not in FUNCTIONS):
            raise ValueError(node.id)
    if isinstance(node, ast.Attribute):
        if not isinstance(node.ctx, ast.Load) or node.attr not in METHODS:
            raise ValueError(node.attr)
    if isinstance(node, ast.Call) and not isinstance(node.func, ast.Attribute):
        if not isinstance(node.func, ast.Name) or node.func.id not in functions:
            raise ValueError("indirect or unsupported call")
    for child in ast.iter_child_nodes(node):
        check(child, functions)


def main():
    module = ast.parse(Path(sys.argv[1]).read_bytes())
    try:
        if len(module.body) != 1 or not isinstance(module.body[0], ast.FunctionDef):
            raise ValueError("unexpected module structure")
        functions = FUNCTIONS | {node.name for node in ast.walk(module) if isinstance(node, ast.FunctionDef)}
        for statement in module.body[0].body:
            check(statement, functions)
    except ValueError as denied:
        print("Unsupported answer operation:", denied, file=sys.stderr)
        return 51
    return 0


if __name__ == "__main__":
    sys.exit(main())
