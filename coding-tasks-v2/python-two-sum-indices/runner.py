"""답안을 입력마다 한 번씩 호출하고 반환값과 호출 후 입력을 그대로 기록한다.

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
    return text.replace("\t", " ").replace("\n", " ").replace("\r", " ")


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
        lines = [line.rstrip("\n") for line in handle if line.strip()]
    with open(sys.argv[2], "w", encoding="utf-8") as out:
        for line in lines:
            index, raw_input = line.split("\t", 1)
            list_text, number_text = raw_input.split("|", 1)
            values = parse(list_text)
            target = int(number_text.strip())
            try:
                kind, value = "ok", integer_list_text(solution.two_sum_indices(values, target))
            except BaseException as exc:  # SystemExit 등도 답안의 실행 오류로 기록한다.
                message = str(exc)
                kind, value = "error", type(exc).__name__ + (": " + message if message else "")
                frames = [frame for frame in traceback.extract_tb(exc.__traceback__)
                          if frame.filename.endswith("solution.py")]
                if frames:
                    value += " [solution.py:%d]" % frames[-1].lineno
            out.write("\t".join((index, kind, clean(value), clean(repr(values) + " | " + repr(target)))) + "\n")
            out.flush()


if __name__ == "__main__":
    main()
