"""기억 검색 설정별로 별도 집계한다. 검색 켬에 검색 결과가 0건인 실행도 포함한다."""
import json
import sys


def add_memory_option(parser):
    parser.add_argument("--memory", choices=("off", "on", "both"), default="both",
                        help="검색 설정별 집계. 기본은 기록된 조건을 각각 집계한다.")


def write_reports(out, name, mode, build, render):
    reports = []
    sections = []
    for enabled in (False, True):
        label = "on" if enabled else "off"
        if mode not in ("both", label):
            continue
        report = build(enabled)
        if not report["runs"]:
            continue
        report["memory"] = label
        reports.append(report)
        title, rest = render(report).split("\n", 1)
        sections.append(f"{title} · 기억 검색 {'켬' if enabled else '끔'}\n{rest}")
    if not reports:
        print("지정한 흐름과 검색 조건에 집계할 실행이 없습니다.", file=sys.stderr)
        return 2

    # 기존 분석 코드가 읽는 최상위 필드는 한 조건만 담는다. 혼합 입력에서도 분모를 합치지 않는다.
    primary = reports[0]
    if len(reports) == 2:
        primary["memoryOn"] = reports[1]
    text = "\n\n".join(sections)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name}.json").write_text(json.dumps(primary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out / f"{name}.md").write_text(text, encoding="utf-8")
    print(text)
    return 0
