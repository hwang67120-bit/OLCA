"""Allow data operations in the task function, before importing any answer code.

  answer-policy.py <answer file> [policy version]

Version 1 (default) is the policy every record before 2026-12-11 was judged with.
Version 2 additionally allows `raise` of a built-in exception (Java answers could always `throw`).
"""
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


# 정책 2판에서만: raise로 던질 수 있는 내장 예외. 프로세스를 끝내는 종류(SystemExit 등)는 넣지 않는다.
RAISABLE = set(name for name, value in vars(builtins).items()
               if isinstance(value, type) and issubclass(value, Exception))


POLICY_VERSION = 1


def check_raise(node, functions):
    """raise <내장 예외> 또는 raise <내장 예외>(인자...) 만 허용한다. 인자는 평소 규칙으로 검사한다."""
    for target in (node.exc, node.cause):
        if target is None:
            continue
        call = target if isinstance(target, ast.Call) else None
        name = call.func if call else target
        if not isinstance(name, ast.Name) or name.id not in RAISABLE:
            raise ValueError("raise of unsupported exception")
        if call:
            for child in list(call.args) + list(call.keywords):
                check(child, functions)


def check(node, functions):
    if POLICY_VERSION >= 2 and isinstance(node, ast.Raise):
        check_raise(node, functions)
        return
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
    global POLICY_VERSION
    version = sys.argv[2] if len(sys.argv) > 2 else "1"
    if version not in ("1", "2"):
        print("Unknown answer policy version:", version, file=sys.stderr)
        return 2
    POLICY_VERSION = int(version)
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
