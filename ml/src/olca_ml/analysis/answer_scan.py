"""저장된 답안 본문을 실행하지 않고 훑는 규칙들. rejudge.py와 survey-answers.py가 함께 쓴다.

여기의 판정은 모두 "후보"다. 컴파일러의 타입 정보를 쓰지 않으므로 놓치거나 잘못 잡을 수 있다.
"""
import ast
import re

BOXED_CALL = re.compile(r"^[A-Za-z_]\w*(\.[A-Za-z_]\w*)*\.(get|getFirst|getLast|peek|peekFirst|peekLast|poll|pollFirst|"
                        r"pollLast|pop|remove|next|previous|getKey|getValue|getOrDefault|firstKey|lastKey|first|last|"
                        r"element|set)\(.*\)$", re.S)
BOXED_DECLARATION = re.compile(r"\bInteger\s+([A-Za-z_]\w*)\s*(?=[=;:,)])")
STOP_WORDS = ("return", "case", "throw", "assert", "else", "yield")


def strip_java(text):
    """주석과 문자열·문자 리터럴을 같은 길이의 공백으로 바꾼다(줄 번호와 위치 유지)."""
    out, i, n = [], 0, len(text)
    while i < n:
        two = text[i:i + 2]
        if two == "//":
            j = text.find("\n", i)
            j = n if j < 0 else j
        elif two == "/*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
        elif text[i] in "\"'":
            quote, j = text[i], i + 1
            while j < n and text[j] != quote and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            j = min(n, j + 1)
        else:
            out.append(text[i])
            i += 1
            continue
        out.append("".join(c if c == "\n" else " " for c in text[i:j]))
        i = j
    return "".join(out)


def operand(text, position, step):
    """비교 연산자 옆의 피연산자를 괄호 깊이를 맞춰 잘라 낸다. step은 -1(왼쪽) 또는 1(오른쪽)."""
    depth, i, chars = 0, position, []
    opening, closing = ("(", ")") if step > 0 else (")", "(")
    while 0 <= i < len(text):
        c = text[i]
        if c == opening:
            depth += 1
        elif c == closing:
            if depth == 0:
                break
            depth -= 1
        elif depth == 0:
            pair = text[i:i + 2] if step > 0 else text[max(0, i - 1):i + 1]
            if c in ";,{}?:" or pair in ("&&", "||"):
                break
            if c in "=!<>+-*/%&|^":
                break
        chars.append(c)
        i += step
    value = "".join(chars if step > 0 else reversed(chars)).strip()
    for word in STOP_WORDS:
        if value.startswith(word + " ") or value == word:
            value = value[len(word):].strip()
    while value.startswith("(") and value.endswith(")") and balanced(value[1:-1]):
        value = value[1:-1].strip()
    return value


def balanced(text):
    depth = 0
    for c in text:
        depth += c == "("
        depth -= c == ")"
        if depth < 0:
            return False
    return depth == 0


def java_identity_comparisons(body):
    """상자에 든 정수(Integer) 둘을 ==나 !=로 견주는 것으로 보이는 줄. [(줄 번호, 줄)]"""
    text = strip_java(body)
    boxed_names = set(BOXED_DECLARATION.findall(text))

    def boxed(value):
        return value in boxed_names or bool(BOXED_CALL.match(value))

    found = []
    for match in re.finditer(r"(?<![=!<>+\-*/%&|^])(==|!=)(?!=)", text):
        left = operand(text, match.start() - 1, -1)
        right = operand(text, match.end(), 1)
        if boxed(left) and boxed(right):
            line = text.count("\n", 0, match.start()) + 1
            found.append((line, body.splitlines()[line - 1].strip()))
    return found


def python_identity_comparisons(body):
    """None·True·False가 아닌 값을 is / is not으로 견주는 줄. 본문만 받아 함수로 감싸 읽는다."""
    source = "def _f():\n" + "".join("    " + line + "\n" for line in body.splitlines())
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Compare):
            continue
        values = [node.left] + list(node.comparators)
        for index, op in enumerate(node.ops):
            if not isinstance(op, (ast.Is, ast.IsNot)):
                continue
            pair = values[index:index + 2]
            if any(isinstance(v, ast.Constant) and (v.value is None or isinstance(v.value, bool)) for v in pair):
                continue
            found.append((node.lineno - 1, body.splitlines()[node.lineno - 2].strip()))
    return found


def identity_comparisons(task_id, body):
    if task_id.startswith("java-"):
        return java_identity_comparisons(body)
    if task_id.startswith("python-"):
        return python_identity_comparisons(body)
    return []
