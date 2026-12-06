#!/usr/bin/env python3
"""공식 문서의 예제 코드를 근거 자료로 정제한다. 표준 라이브러리만 쓴다.

  collect <sources.tsv> <candidates.jsonl>   허용된 공식 문서에서 코드 블록과 앞 설명을 모은다 (네트워크 필요)
  verify  <candidates.jsonl> <out-dir> [--syntax-only]
                                             후보를 하나씩 검사해 통과한 것만 <out-dir>/<언어>.jsonl 에 쓴다

verify는 문서에서 가져온 코드를 실행하므로 네트워크가 끊긴 컨테이너 안에서 돌린다(build-evidence.sh).
--syntax-only는 코드를 실행하지 않고 문법만 본다. 격리된 컨테이너가 없을 때는 이것만 쓴다.
확인 수준: executed = 실제로 실행됨(파이썬 대화형 예시는 출력까지 문서와 같음), syntax = 문법만 확인됨.
어느 쪽도 아니면 버린다.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from html.parser import HTMLParser

ALLOWED_HOSTS = {"docs.python.org", "docs.oracle.com"}
MAX_CODE_LINES = 40
MAX_CONTEXT_CHARS = 500
RUN_TIMEOUT_SECONDS = 5
EXECUTE = True  # verify --syntax-only 이면 False
BLOCK_CLASS = {"python": "highlight", "java": "codeblock"}
HEADINGS = {"h1", "h2", "h3", "h4"}
TEXT_BLOCKS = {"p", "dt", "dd", "li"}
VOID_TAGS = {"br", "hr", "img", "input", "meta", "link", "area", "base", "col", "embed", "source", "track", "wbr"}


class DocParser(HTMLParser):
    """제목, 문단, 코드 블록을 문서 순서대로 뽑는다. 주석 처리된 부분은 HTMLParser가 건너뛴다."""

    def __init__(self, block_class):
        super().__init__(convert_charrefs=True)
        self.block_class = block_class
        self.items = []  # (종류, 글, 앵커)
        self.stack = []
        self.capture = None  # [종류, 조각들, 시작 깊이]
        self.anchor = ""
        self.skip_depth = None

    def handle_starttag(self, tag, attrs):
        if tag in VOID_TAGS:
            if tag == "br" and self.capture:
                self.capture[1].append("\n")
            return
        attributes = dict(attrs)
        self.stack.append(tag)
        if attributes.get("id"):
            self.anchor = attributes["id"]
        elif tag == "a" and attributes.get("name"):
            self.anchor = attributes["name"]
        if self.skip_depth is not None:
            return
        if tag in ("script", "style", "nav"):
            self.skip_depth = len(self.stack)
            return
        if self.capture is None:
            classes = (attributes.get("class") or "").split()
            if tag == "div" and self.block_class in classes:
                self.capture = ["code", [], len(self.stack)]
            elif tag in HEADINGS:
                self.capture = ["heading", [], len(self.stack)]
            elif tag in TEXT_BLOCKS:
                self.capture = ["text", [], len(self.stack)]
        elif self.capture[0] == "text" and tag == "div" and self.block_class in (attributes.get("class") or "").split():
            self.finish()  # 문단 안에 든 코드 블록: 문단을 먼저 닫는다.
            self.capture = ["code", [], len(self.stack)]

    def handle_endtag(self, tag):
        if tag in VOID_TAGS or tag not in self.stack:
            return
        while self.stack:
            depth = len(self.stack)
            closed = self.stack.pop()
            if self.skip_depth == depth:
                self.skip_depth = None
            if self.capture and self.capture[2] == depth:
                self.finish()
            if closed == tag:
                break

    def handle_data(self, data):
        if self.capture and self.skip_depth is None:
            self.capture[1].append(data)

    def finish(self):
        kind, parts, _ = self.capture
        self.capture = None
        text = "".join(parts)
        if kind == "code":
            text = text.replace("\r\n", "\n").strip("\n")
        else:
            text = re.sub(r"\s+", " ", text).replace("¶", "").strip()
        if text.strip():
            self.items.append((kind, text, self.anchor))


def collect(sources_path, out_path):
    seen, written = set(), 0
    with open(sources_path, encoding="utf-8") as sources, open(out_path, "w", encoding="utf-8") as out:
        for line in sources:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            language, url = line.split("\t")
            if urllib.parse.urlparse(url).hostname not in ALLOWED_HOSTS or language not in BLOCK_CLASS:
                sys.exit("허용되지 않은 출처입니다: " + line)
            try:
                with urllib.request.urlopen(url, timeout=40) as response:
                    final_url = response.geturl()
                    if urllib.parse.urlparse(final_url).hostname not in ALLOWED_HOSTS:
                        sys.exit("허용되지 않은 주소로 넘어갔습니다: " + final_url)
                    html = response.read().decode("utf-8", errors="replace")
            except OSError as error:
                print("건너뜀 %s (%s)" % (url, error), file=sys.stderr)
                continue
            parser = DocParser(BLOCK_CLASS[language])
            parser.feed(html)
            title = next((text for kind, text, _ in parser.items if kind == "heading"), final_url)
            heading, context, count = title, "", 0
            for kind, text, anchor in parser.items:
                if kind == "heading":
                    heading, context = text, ""
                elif kind == "text":
                    context = text
                else:
                    lines = text.count("\n") + 1
                    key = hashlib.sha256((language + "\0" + text).encode("utf-8")).hexdigest()[:16]
                    if lines <= MAX_CODE_LINES and key not in seen:
                        seen.add(key)
                        out.write(json.dumps({
                            "id": key, "language": language, "sourceUrl": final_url + ("#" + anchor if anchor else ""),
                            "sourceTitle": title, "heading": heading,
                            "context": context[-MAX_CONTEXT_CHARS:], "code": text,
                        }, ensure_ascii=False) + "\n")
                        count += 1
            written += count
            print("%4d개  %s" % (count, final_url), file=sys.stderr)
    print("후보 %d개" % written, file=sys.stderr)


# ----- 검사 -----

PYTHON_DOCTEST = r"""
import doctest, sys
source = open(sys.argv[1], encoding="utf-8").read()
test = doctest.DocTestParser().get_doctest(source, {}, "evidence", None, 0)
runner = doctest.DocTestRunner(verbose=False, optionflags=doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE)
runner.run(test, out=lambda text: None)
sys.exit(1 if runner.failures or not runner.tries else 0)
"""


def run(command, cwd):
    try:
        return subprocess.run(command, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=RUN_TIMEOUT_SECONDS, text=True)
    except subprocess.TimeoutExpired:
        return None


def verify_python(code, work):
    path = os.path.join(work, "snippet.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(code + "\n")
    interactive = code.lstrip().startswith(">>>")
    if interactive:
        done = EXECUTE and run([sys.executable, "-I", "-c", PYTHON_DOCTEST, path], work)
        if done and done.returncode == 0:
            return "executed"
        # 출력이 문서와 다르거나 앞 예시에 기대는 대화형 예시: 입력 줄만 모아 문법을 본다.
        lines = [line[4:] for line in code.splitlines() if line.startswith((">>> ", "... "))]
        code = "\n".join(lines)
    else:
        done = EXECUTE and run([sys.executable, "-I", path], work)
        if done and done.returncode == 0:
            return "executed"
    try:
        compile(code, "<evidence>", "exec", flags=0x0400, dont_inherit=True)  # PyCF_ONLY_AST: 실행하지 않고 문법만
        return "syntax"
    except (SyntaxError, ValueError):
        return None


JAVA_IMPORTS = "import java.util.*;\nimport java.util.function.*;\nimport java.util.stream.*;\n"
# 선언을 못 찾은 이름은 문서의 앞뒤 문맥에 기대는 조각이므로 문법 통과로 본다. 그 밖의 오류는 버린다.
JAVA_CONTEXT_ERRORS = ("compiler.err.cant.resolve", "compiler.err.doesnt.exist", "compiler.err.var.might.not.have.been.initialized",
                       "compiler.err.cant.apply", "compiler.err.prob.found.req", "compiler.err.not.def.public",
                       "compiler.err.missing.ret.stmt", "compiler.err.class.public.should.be.in.file",
                       "compiler.err.already.defined", "compiler.err.unreported.exception",
                       "compiler.err.cant.deref", "compiler.err.incomparable.types", "compiler.err.non-static.cant.be.ref",
                       "compiler.err.does.not.override.abstract", "compiler.err.not.stmt")


def verify_java(code, work):
    wrappers = [
        "%s",
        JAVA_IMPORTS + "%s",
        JAVA_IMPORTS + "class Evidence {\n%s\n}\n",
        JAVA_IMPORTS + "class Evidence {\nvoid evidence() throws Exception {\n%s\n}\n}\n",
        JAVA_IMPORTS + "class Evidence {\nObject evidence() throws Exception {\nreturn\n%s\n;\n}\n}\n",
    ]
    best = None
    for index, wrapper in enumerate(wrappers):
        directory = os.path.join(work, "w%d" % index)
        os.makedirs(directory)
        with open(os.path.join(directory, "Evidence.java"), "w", encoding="utf-8") as handle:
            handle.write(wrapper % code)
        done = subprocess.run(["javac", "-proc:none", "-XDrawDiagnostics", "-Xmaxerrs", "200", "-d",
                               os.path.join(directory, "out"), "Evidence.java"], cwd=directory,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=60, text=True)
        if done.returncode == 0:
            return "executed" if EXECUTE and run_java_main(directory) else "syntax"
        errors = re.findall(r"compiler\.err\.[\w.\-]+", done.stdout)
        if errors and all(error.startswith(JAVA_CONTEXT_ERRORS) for error in errors) and "compiler.err.not.stmt" not in errors:
            best = "syntax"
    return best


def run_java_main(directory):
    out = os.path.join(directory, "out")
    for name in sorted(os.listdir(out)) if os.path.isdir(out) else []:
        if name.endswith(".class") and "$" not in name:
            listing = subprocess.run(["javap", "-cp", out, name[:-6]], stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, timeout=30).stdout
            if "public static void main(java.lang.String[])" in listing:
                done = run(["java", "-cp", out, name[:-6]], directory)
                return done is not None and done.returncode == 0
    return False


def verify(candidates_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    kept, counts = {}, {}
    with open(candidates_path, encoding="utf-8") as candidates:
        for line in candidates:
            item = json.loads(line)
            language = item["language"]
            with tempfile.TemporaryDirectory() as work:
                level = (verify_python if language == "python" else verify_java)(item["code"], work)
            counts[(language, level or "rejected")] = counts.get((language, level or "rejected"), 0) + 1
            if level:
                item["verified"] = level
                kept.setdefault(language, []).append(item)
    for language, items in kept.items():
        with open(os.path.join(out_dir, language + ".jsonl"), "w", encoding="utf-8") as out:
            for item in items:
                out.write(json.dumps(item, ensure_ascii=False) + "\n")
    for (language, level), count in sorted(counts.items()):
        print("%-7s %-9s %d" % (language, level, count), file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "collect":
        collect(sys.argv[2], sys.argv[3])
    elif len(sys.argv) in (4, 5) and sys.argv[1] == "verify" and sys.argv[4:] in ([], ["--syntax-only"]):
        EXECUTE = len(sys.argv) == 4
        verify(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
