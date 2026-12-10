#!/usr/bin/env python3
"""scripts/coding/task-specs.json의 문제 정의로 과제 폴더(coding-tasks/<언어>-<이름>/)를 만든다.

  python3 scripts/coding/make-tasks.py [--check] [--specs <정의 파일> --out <과제 폴더>]

--specs와 --out은 과제의 다른 버전을 따로 만들 때 쓴다(예: scripts/coding/task-specs-v2.json →
coding-tasks-v2/). 둘은 함께 줘야 하고, 주지 않으면 기본 정의와 coding-tasks/를 쓴다.

문제 하나가 Java 과제와 Python 과제 두 개가 된다. 만드는 것은 요구사항 글, 고정된 선언, 빈 답안 템플릿,
실행 도우미, 판정 사례뿐이다. 정답 구현은 정의에도, 만들어지는 폴더에도 없다.
--check는 파일을 쓰지 않고, 폴더가 정의와 다르면 종료 코드 1로 끝난다.

입력은 정수 목록 하나, 또는 정수 목록과 정수 하나("[1, 2, 3] | 2")이고 반환은 정수 목록, 정수, 참/거짓이다.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPECS = ROOT / "scripts/coding/task-specs.json"
TASKS = ROOT / "coding-tasks"

JAVA_RETURN = {"list": "List<Integer>", "int": "int", "bool": "boolean"}
PYTHON_RETURN = {"list": "list[int]", "int": "int", "bool": "bool"}

JAVA_TEMPLATE = """import java.util.*;

public final class Solution {

    private Solution() {
    }

    %(signature)s {
        // OLCA_BODY_BEGIN
        throw new UnsupportedOperationException("not implemented");
        // OLCA_BODY_END
    }
}
"""

PYTHON_TEMPLATE = """%(signature)s
    # OLCA_BODY_BEGIN
    raise NotImplementedError("not implemented")
    # OLCA_BODY_END
"""

JAVA_RESULT = {
    "list": "integerListText(Solution.%(method)s(%(call)s))",
    "int": "String.valueOf(Solution.%(method)s(%(call)s))",
    "bool": "String.valueOf(Solution.%(method)s(%(call)s))",
}

JAVA_RUNNER = """import java.io.BufferedWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * 답안을 입력마다 한 번씩 호출하고 반환값과 호출 후 입력을 그대로 기록한다.
 * 기대값은 이 파일에도, 이 프로그램이 도는 환경에도 없다. 통과 여부는 별도 단계에서 정한다.
 */
public final class Runner {

    public static void main(String[] args) throws Exception {
        List<String> lines = Files.readAllLines(Path.of(args[0]), StandardCharsets.UTF_8);
        try (BufferedWriter out = Files.newBufferedWriter(Path.of(args[1]), StandardCharsets.UTF_8)) {
            for (String line : lines) {
                if (line.isBlank()) {
                    continue;
                }
                String[] parts = line.split("\\t", 2);
%(parse)s
                String kind;
                String value;
                try {
                    value = %(result)s;
                    kind = "ok";
                } catch (Throwable t) {
                    kind = "error";
                    value = t.getClass().getName() + (t.getMessage() == null ? "" : ": " + t.getMessage());
                    for (StackTraceElement frame : t.getStackTrace()) {
                        if (frame.getClassName().equals("Solution") && frame.getLineNumber() > 0) {
                            value += " [Solution.java:" + frame.getLineNumber() + "]";
                            break;
                        }
                    }
                }
                out.write(parts[0] + "\\t" + kind + "\\t" + clean(value) + "\\t" + clean(%(after)s));
                out.newLine();
                out.flush();
            }
        }
    }

    private static String integerListText(List<?> values) {
        List<Integer> snapshot = new ArrayList<>();
        for (Object value : values) {
            if (!(value instanceof Integer number)) {
                throw new IllegalArgumentException("Expected a list of integers");
            }
            snapshot.add(number);
        }
        return snapshot.toString();
    }

    private static List<Integer> parse(String text) {
        List<Integer> values = new ArrayList<>();
        String inner = text.strip().substring(1, text.strip().length() - 1).strip();
        if (!inner.isEmpty()) {
            for (String part : inner.split(",")) {
                // 캐시 범위 밖의 값은 호출마다 서로 다른 Integer 객체가 된다.
                values.add(Integer.valueOf(Integer.parseInt(part.strip())));
            }
        }
        return values;
    }

    private static String clean(String text) {
        return text.replace('\\t', ' ').replace('\\n', ' ').replace('\\r', ' ');
    }
}
"""

PYTHON_RESULT = {
    "list": "integer_list_text(%s)",
    "int": "integer_text(%s)",
    "bool": "boolean_text(%s)",
}

PYTHON_RUNNER = '''"""답안을 입력마다 한 번씩 호출하고 반환값과 호출 후 입력을 그대로 기록한다.

기대값은 이 파일에도, 이 프로그램이 도는 환경에도 없다. 통과 여부는 별도 단계에서 정한다.
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def parse(text):
    inner = text.strip()[1:-1].strip()
    return [int(part) for part in inner.split(",")] if inner else []


def clean(text):
    return text.replace("\\t", " ").replace("\\n", " ").replace("\\r", " ")


def integer_list_text(values):
    if type(values) is not list or any(type(value) is not int for value in values):
        raise ValueError("Expected a list of integers")
    return repr(values)


def integer_text(value):
    if type(value) is not int:
        raise ValueError("Expected an integer")
    return repr(value)


def boolean_text(value):
    if type(value) is not bool:
        raise ValueError("Expected a boolean")
    return "true" if value else "false"


def main():
    import solution

    with open(sys.argv[1], encoding="utf-8") as handle:
        lines = [line.rstrip("\\n") for line in handle if line.strip()]
    with open(sys.argv[2], "w", encoding="utf-8") as out:
        for line in lines:
            index, raw_input = line.split("\\t", 1)
%(parse)s
            try:
                kind, value = "ok", %(result)s
            except BaseException as exc:  # SystemExit 등도 답안의 실행 오류로 기록한다.
                message = str(exc)
                kind, value = "error", type(exc).__name__ + (": " + message if message else "")
                frames = [frame for frame in traceback.extract_tb(exc.__traceback__)
                          if frame.filename.endswith("solution.py")]
                if frames:
                    value += " [solution.py:%%d]" %% frames[-1].lineno
            out.write("\\t".join((index, kind, clean(value), clean(%(after)s))) + "\\n")
            out.flush()


if __name__ == "__main__":
    main()
'''


def files_for(spec, language):
    second = spec.get("secondArg")
    cases = "".join("\t".join(case) + "\n" for case in spec["cases"])
    requirement = "\n".join(spec["requirement"]) + "\n"
    if language == "java":
        method = spec["javaMethod"]
        parameters = "List<Integer> input" + (", int %s" % second if second else "")
        signature = "public static %s %s(%s)" % (JAVA_RETURN[spec["returns"]], method, parameters)
        if second:
            parse = ('                String[] arguments = parts[1].split("\\\\|", 2);\n'
                     "                List<Integer> input = parse(arguments[0]);\n"
                     "                int %s = Integer.parseInt(arguments[1].strip());" % second)
            call, after = "input, " + second, 'integerListText(input) + " | " + ' + second
        else:
            parse, call, after = "                List<Integer> input = parse(parts[1]);", "input", "integerListText(input)"
        return signature, method, {
            "task.md": requirement,
            "Solution.java": JAVA_TEMPLATE % {"signature": signature},
            "Runner.java": JAVA_RUNNER % {"parse": parse, "after": after,
                                          "result": JAVA_RESULT[spec["returns"]] % {"method": method, "call": call}},
            "cases.tsv": cases,
        }
    function = spec["pythonFunction"]
    parameters = "values: list[int]" + (", %s: int" % second if second else "")
    signature = "def %s(%s) -> %s:" % (function, parameters, PYTHON_RETURN[spec["returns"]])
    if second:
        parse = ('            list_text, number_text = raw_input.split("|", 1)\n'
                 "            values = parse(list_text)\n"
                 "            %s = int(number_text.strip())" % second)
        call, after = "solution.%s(values, %s)" % (function, second), 'repr(values) + " | " + repr(%s)' % second
    else:
        parse, call, after = "            values = parse(raw_input)", "solution.%s(values)" % function, "repr(values)"
    return signature, function, {
        "task.md": requirement,
        "solution.py": PYTHON_TEMPLATE % {"signature": signature},
        "runner.py": PYTHON_RUNNER % {"parse": parse, "after": after, "result": PYTHON_RESULT[spec["returns"]] % call},
        "cases.tsv": cases,
    }


def arguments(argv):
    check, specs, tasks = False, SPECS, TASKS
    rest = list(argv)
    while rest:
        name = rest.pop(0)
        if name == "--check":
            check = True
        elif name in ("--specs", "--out") and rest:
            value = Path(rest.pop(0))
            value = value if value.is_absolute() else ROOT / value
            specs, tasks = (value, tasks) if name == "--specs" else (specs, value)
        else:
            sys.exit(__doc__)
    if (specs == SPECS) != (tasks == TASKS):
        sys.exit("--specs와 --out은 함께 줘야 합니다(기본 과제 폴더에 다른 정의를 섞지 않기 위해).")
    return check, specs, tasks


def main():
    check, specs_file, tasks_dir = arguments(sys.argv[1:])
    stale = []
    for spec in json.loads(specs_file.read_text(encoding="utf-8")):
        for language in ("java", "python"):
            signature, name, files = files_for(spec, language)
            answer, runner = ("Solution.java", "Runner.java") if language == "java" else ("solution.py", "runner.py")
            files["task.properties"] = ("language=%s\nanswerFile=%s\nrunnerFile=%s\ncasesFile=cases.tsv\n"
                                        "methodName=%s\nsignature=%s\n" % (language, answer, runner, name, signature))
            directory = tasks_dir / ("%s-%s" % (language, spec["name"]))
            for file_name, content in files.items():
                path = directory / file_name
                if check:
                    if not path.is_file() or path.read_text(encoding="utf-8") != content:
                        stale.append(str(path.relative_to(ROOT)))
                else:
                    directory.mkdir(parents=True, exist_ok=True)
                    path.write_text(content, encoding="utf-8", newline="\n")
    if stale:
        print("정의와 다른 파일:\n  " + "\n  ".join(stale), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
