"""OLCA 앱 창. 펫을 두 번 누르면 열린다.

과제를 골라 실행하고, 진행 기록과 끝난 실행의 답안·실패 내용·수정 차이·최종 결과를 본다.
실행과 판정은 모두 OLCA 서버가 한다. 이 창은 서버 API를 부르고 결과를 보여 주기만 한다.
"""
import json
import threading
import tkinter as tk
import urllib.error
import urllib.request
from tkinter import ttk

TONE_COLOR = {"ok": "#1f9d68", "bad": "#d1435b", "wait": "#b7791f", "run": "#4f7cf7", "idle": "#6b7285"}
TABS = [("result", "결과"), ("evidence", "근거"), ("first", "1차 답안"), ("feedback", "실패 내용"), ("second", "2차 답안"), ("diff", "수정 차이")]
EMPTY = {"result": "아직 끝난 실행이 없습니다.", "evidence": "", "first": "", "feedback": "", "second": "", "diff": ""}


def status_tone(status):
    if status.startswith("PASS_"):
        return "ok"
    return "wait" if status == "ENV_UNVERIFIABLE" else "bad"


class AppWindow:
    def __init__(self, root, base_url, post_to_ui, fonts):
        self.base_url = base_url
        self.post_to_ui = post_to_ui  # 다른 스레드에서 화면 갱신 함수를 메인 스레드로 넘긴다.
        self.tasks = {}
        self.running = False
        self.connected = False

        self.top = tk.Toplevel(root)
        self.top.title("OLCA 코딩 어시스턴트")
        self.top.geometry("860x620")
        self.top.minsize(680, 480)
        self.top.protocol("WM_DELETE_WINDOW", self.top.withdraw)
        text_font, mono_font = fonts

        bar = ttk.Frame(self.top, padding=(10, 10, 10, 4))
        bar.pack(fill="x")
        ttk.Label(bar, text="과제").pack(side="left")
        self.task_box = ttk.Combobox(bar, state="readonly", width=34)
        self.task_box.pack(side="left", padx=(6, 8))
        self.task_box.bind("<<ComboboxSelected>>", lambda event: self.show_requirement())
        self.run_button = ttk.Button(bar, text="실행", command=self.start_run, state="disabled")
        self.run_button.pack(side="left")
        self.status = tk.Label(bar, text="서버에 연결하는 중…", fg=TONE_COLOR["idle"], font=text_font)
        self.status.pack(side="left", padx=12)

        self.requirement = tk.Text(self.top, height=6, wrap="word", font=text_font, relief="flat",
                                   bg="#f4f5f8", padx=8, pady=6, state="disabled")
        self.requirement.pack(fill="x", padx=10, pady=(0, 6))

        panes = ttk.Panedwindow(self.top, orient="horizontal")
        panes.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        log_frame = ttk.Labelframe(panes, text="진행 기록")
        self.log = tk.Text(log_frame, width=34, wrap="word", font=text_font, state="disabled", relief="flat")
        log_scroll = ttk.Scrollbar(log_frame, command=self.log.yview)
        self.log.configure(yscrollcommand=log_scroll.set)
        log_scroll.pack(side="right", fill="y")
        self.log.pack(fill="both", expand=True)
        for tone, color in TONE_COLOR.items():
            self.log.tag_configure(tone, foreground=color)
        self.log.tag_configure("head", foreground="#1f2430", font=(text_font[0], text_font[1], "bold"))
        panes.add(log_frame, weight=1)

        self.notebook = ttk.Notebook(panes)
        self.views = {}
        for key, label in TABS:
            frame = ttk.Frame(self.notebook)
            view = tk.Text(frame, wrap="none", font=mono_font, state="disabled", relief="flat")
            scroll_y = ttk.Scrollbar(frame, command=view.yview)
            scroll_x = ttk.Scrollbar(frame, orient="horizontal", command=view.xview)
            view.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
            scroll_y.pack(side="right", fill="y")
            scroll_x.pack(side="bottom", fill="x")
            view.pack(fill="both", expand=True)
            self.notebook.add(frame, text=label)
            self.views[key] = view
        panes.add(self.notebook, weight=2)
        self.fill_views(EMPTY)

    def show(self):
        self.top.deiconify()
        self.top.lift()

    # ----- 서버 호출 (별도 스레드에서 부르고, 결과는 메인 스레드로 넘긴다) -----

    def request(self, path, body=None, timeout=10):
        data = None if body is None else json.dumps(body).encode("utf-8")
        headers = {} if body is None else {"Content-Type": "application/json"}
        with urllib.request.urlopen(urllib.request.Request(self.base_url + path, data=data, headers=headers),
                                    timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    def in_background(self, work, on_done, on_error):
        def target():
            try:
                result = work()
            except (urllib.error.URLError, OSError, ValueError) as error:
                self.post_to_ui(lambda: on_error(error))
            else:
                self.post_to_ui(lambda: on_done(result))
        threading.Thread(target=target, daemon=True).start()

    # ----- 펫이 알려 주는 일 -----

    def on_connected(self):
        self.connected = True
        self.set_status("idle", "대기 중")
        self.in_background(lambda: self.request("/api/coding/tasks"), self.set_tasks,
                           lambda error: self.set_status("bad", "과제 목록을 읽지 못했습니다: %s" % error))

    def on_disconnected(self):
        self.connected = False
        self.running = False
        self.set_status("wait", "서버에 연결할 수 없습니다 (%s)" % self.base_url)
        self.update_button()

    def on_event(self, event):
        phase, attempt = event.get("phase", ""), event.get("attempt", 0)
        if phase == "RUN_STARTED":
            self.running = True
            self.append_log("\n%s\n" % event.get("taskId", ""), "head")
            self.fill_views(dict(EMPTY, result="실행 중입니다…"))
        tone = "run"
        if phase == "RUN_FINISHED":
            self.running = False
            message = event.get("message", "")
            tone = "ok" if "PASS_" in message else "wait" if "ENV_UNVERIFIABLE" in message else "bad"
            self.load_detail(event.get("runId", ""))
        prefix = "%d차 · " % attempt if attempt > 0 and phase != "RUN_FINISHED" else ""
        self.append_log("%s  %s%s\n" % (event.get("time", "")[11:19], prefix, event.get("message", "")), tone)
        self.set_status(tone, "실행 중" if self.running else event.get("message", ""))
        self.update_button()

    # ----- 화면 -----

    def set_tasks(self, tasks):
        self.tasks = {task["id"]: task for task in tasks}
        self.task_box.configure(values=list(self.tasks))
        if self.tasks and self.task_box.get() not in self.tasks:
            self.task_box.current(0)
        self.show_requirement()
        self.update_button()

    def show_requirement(self):
        task = self.tasks.get(self.task_box.get())
        text = "" if task is None else "%s\n\n%s" % (task["signature"], task["requirement"])
        self.set_text(self.requirement, text)

    def start_run(self):
        task_id = self.task_box.get()
        if not task_id or self.running:
            return
        self.running = True
        self.update_button()
        self.set_status("run", "실행을 요청했습니다…")
        # 끝날 때까지 응답이 오지 않으므로 시간 제한을 두지 않는다. 결과는 진행 기록의 종료 이벤트로 받는다.
        self.in_background(lambda: self.request("/api/coding/runs", {"taskId": task_id}, timeout=None),
                           lambda result: None, self.run_failed)

    def run_failed(self, error):
        self.running = False
        self.update_button()
        self.set_status("bad", "실행 요청이 실패했습니다: %s" % error)

    def load_detail(self, run_id):
        if run_id:
            self.in_background(lambda: self.request("/api/coding/runs/" + run_id), self.show_detail,
                               lambda error: self.fill_views(dict(EMPTY, result="결과를 읽지 못했습니다: %s" % error)))

    def show_detail(self, detail):
        result = detail["result"]
        lines = ["최종 결과: %s (%s)" % (result.get("statusLabel", ""), result.get("status", "")),
                 "과제: %s" % result.get("taskId", ""),
                 "수정 능력 확인: %s" % ("예" if result.get("repairVerified") else "아니오"),
                 "실행 환경: %s" % result.get("runtime", "")]
        if result.get("containsInjectedAnswer"):
            lines.append("주의: 검증용으로 넣은 답안이 포함된 실행입니다.")
        if result.get("detail"):
            lines.append("설명: %s" % result["detail"])
        for attempt in result.get("attempts", []):
            lines.append("")
            lines.append("%d차 시도 — %s (답안 출처: %s)" % (attempt.get("attempt", 0), attempt.get("outcome", ""),
                                                      attempt.get("answerSource", "")))
            if attempt.get("detail"):
                lines.append("  %s" % attempt["detail"])
            if attempt.get("publicFailed") or attempt.get("holdoutFailed"):
                lines.append("  실패: 공개 사례 %d개, 비공개 사례 %d개" % (attempt.get("publicFailed", 0),
                                                              attempt.get("holdoutFailed", 0)))
            if attempt.get("hardcodingSuspected"):
                lines.append("  공개 사례만 통과해 하드코딩이 의심됩니다.")
        lines.insert(4, "참고한 공식 문서 근거: %d건" % result.get("evidenceCount", 0))
        lines += ["", "증적 폴더: %s" % result.get("runDirectory", "")]

        answers = {attempt["attempt"]: attempt for attempt in detail.get("attempts", [])}

        def answer(number):
            files = answers.get(number)
            if files is None:
                return "%d차 시도는 없었습니다." % number
            return files.get("answer") or "답안 파일이 만들어지지 않았습니다. 모델 응답:\n\n%s" % (files.get("rawResponse") or "")

        self.fill_views({"result": "\n".join(lines), "evidence": self.evidence_text(detail.get("evidence")), "first": answer(1), "second": answer(2),
                         "feedback": detail.get("feedback") or "모델에 전달한 실패 내용이 없습니다.",
                         "diff": detail.get("answerDiff") or "수정 차이가 없습니다."})
        self.notebook.select(0)

    @staticmethod
    def evidence_text(raw):
        if not raw:
            return "이 실행은 근거 검색을 하지 않았습니다."
        found = json.loads(raw)
        lines = ["검색어: %s" % (", ".join(found.get("terms") or []) or "(없음)")]
        if found.get("note"):
            lines.append("근거 없이 진행: %s" % found["note"])
        for number, item in enumerate(found.get("items") or [], 1):
            level = "실행 확인됨" if item.get("verified") == "executed" else "문법만 확인됨"
            lines += ["", "(%d) %s — %s" % (number, item.get("heading", ""), level), item.get("sourceUrl", "")]
            if item.get("context"):
                lines.append("설명: %s" % item["context"])
            lines += ["", item.get("code", "")]
        return "\n".join(lines)

    def fill_views(self, texts):
        for key, view in self.views.items():
            self.set_text(view, texts.get(key, ""))

    def update_button(self):
        ready = self.connected and not self.running and bool(self.tasks)
        self.run_button.configure(state="normal" if ready else "disabled")

    def set_status(self, tone, text):
        self.status.configure(text=text, fg=TONE_COLOR.get(tone, TONE_COLOR["idle"]))

    def append_log(self, text, tag):
        self.log.configure(state="normal")
        self.log.insert("end", text, tag)
        self.log.see("end")
        self.log.configure(state="disabled")

    @staticmethod
    def set_text(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")
